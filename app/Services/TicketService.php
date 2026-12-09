<?php

namespace App\Services;

use App\Enums\TicketPriority;
use App\Enums\TicketSource;
use App\Enums\TicketStatus;
use App\Models\SlaPolicy;
use App\Models\Ticket;
use App\Models\TicketHistory;
use App\Models\Unit;
use App\Models\User;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Arr;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;
use Throwable;

class TicketService
{
    /** Transaksi diulang otomatis bila terjadi deadlock/serialization failure (lapisan pertahanan kedua). */
    public const TRANSACTION_ATTEMPTS = 3;

    public function __construct(
        private readonly TicketNumberService $numbers,
        private readonly AttachmentService $attachments,
        private readonly AuditService $audit,
        private readonly NotificationService $notifications,
    ) {}

    /**
     * Membuat tiket baru beserta nomor, SLA, lampiran, history, dan audit dalam satu transaksi.
     *
     * @param  array{unit_id:int,category_id:int,subcategory_id?:?int,title:string,description:string,priority?:?string}  $data
     * @param  array<UploadedFile>  $files
     */
    public function create(User $reporter, array $data, array $files = [], TicketSource $source = TicketSource::WEB): Ticket
    {
        return $this->persist($reporter, $data, [], $files, $source);
    }

    /**
     * Lapor Cepat: tiket dari pelapor tanpa akun (scan QR). Mengembalikan tiket dan kode pelacakan
     * dalam bentuk asli — kode hanya ditampilkan sekali; yang disimpan hanya hash-nya.
     *
     * @param  array{unit_id:int,category_id:int,subcategory_id?:?int,title:string,description:string,guest_name:string,guest_division_id:int,guest_phone?:?string}  $data
     * @param  array<UploadedFile>  $photos
     * @return array{0: Ticket, 1: string}
     */
    public function createGuest(array $data, array $photos = []): array
    {
        $code = self::generateTrackingCode();
        $guest = [
            'guest_name' => $data['guest_name'],
            'guest_division_id' => $data['guest_division_id'],
            'guest_phone' => $data['guest_phone'] ?? null,
            'tracking_code_hash' => Hash::make($code),
        ];
        // Prioritas ditentukan IT; pelapor tamu selalu default.
        $ticket = $this->persist(null, Arr::except($data, ['guest_name', 'guest_division_id', 'guest_phone', 'priority']), $guest, $photos, TicketSource::GUEST);

        return [$ticket, $code];
    }

    /** Kode pelacakan 8 karakter tanpa karakter yang mudah tertukar (0/O, 1/I). */
    public static function generateTrackingCode(): string
    {
        $alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
        $code = '';
        for ($i = 0; $i < 8; $i++) {
            $code .= $alphabet[random_int(0, strlen($alphabet) - 1)];
        }

        return $code;
    }

    /** @param  array<string, mixed>  $guest */
    private function persist(?User $reporter, array $data, array $guest, array $files, TicketSource $source): Ticket
    {
        try {
            $ticket = DB::transaction(function () use ($reporter, $data, $guest, $files, $source) {
                $unit = Unit::findOrFail($data['unit_id']);
                $priority = isset($data['priority']) && $data['priority'] !== null
                    ? TicketPriority::from($data['priority'])
                    : TicketPriority::DEFAULT;
                $sla = SlaPolicy::activeFor($priority);
                $now = now();

                $ticket = new Ticket([
                    'user_id' => $reporter?->id,
                    'unit_id' => $unit->id,
                    'category_id' => $data['category_id'],
                    'subcategory_id' => $data['subcategory_id'] ?? null,
                    'title' => $data['title'],
                    'description' => $data['description'],
                    'priority' => $priority,
                    'status' => TicketStatus::NEW,
                    'source' => $source,
                    'sla_policy_id' => $sla?->id,
                    'response_due_at' => $sla ? $now->copy()->addMinutes($sla->response_minutes) : null,
                    'resolution_due_at' => $sla ? $now->copy()->addMinutes($sla->resolution_minutes) : null,
                ]);
                $ticket->forceFill($guest);
                $ticket->ticket_number = $this->numbers->next($unit, $now);
                $ticket->save();

                foreach ($files as $file) {
                    $this->attachments->store($ticket, $file, $reporter);
                }

                $this->history($ticket, $reporter, TicketHistory::CREATED, null, TicketStatus::NEW->value,
                    $files !== [] ? count($files).' lampiran' : null);

                $this->audit->log('ticket.created', $ticket, "Membuat tiket {$ticket->ticket_number}".($reporter ? '' : ' (Lapor Cepat: '.$ticket->guest_name.')'), newValues: [
                    'ticket_number' => $ticket->ticket_number,
                    'unit_id' => $unit->id,
                    'category_id' => $ticket->category_id,
                    'priority' => $priority->value,
                    'source' => $source->value,
                    'attachments' => count($files),
                ]);

                $this->notifications->ticketCreated($ticket, $reporter);

                return $ticket;
            }, attempts: self::TRANSACTION_ATTEMPTS);
        } catch (Throwable $e) {
            $this->attachments->discardWritten();
            throw $e;
        }

        $this->attachments->forgetWritten();

        return $ticket;
    }

    /**
     * Perubahan klasifikasi oleh IT (prioritas / kategori / subkategori).
     * Perubahan prioritas menghitung ulang SLA dari waktu tiket dibuat.
     */
    public function reclassify(Ticket $ticket, User $actor, TicketPriority $priority, int $categoryId, ?int $subcategoryId): Ticket
    {
        return DB::transaction(function () use ($ticket, $actor, $priority, $categoryId, $subcategoryId) {
            $ticket->loadMissing(['category:id,name', 'subcategory:id,name']);
            $oldPriority = $ticket->priority;
            $oldCategory = trim($ticket->category->name.($ticket->subcategory ? ' / '.$ticket->subcategory->name : ''));

            if ($priority !== $oldPriority) {
                $sla = SlaPolicy::activeFor($priority);
                $ticket->fill([
                    'priority' => $priority,
                    'sla_policy_id' => $sla?->id,
                    'response_due_at' => $sla ? $ticket->created_at->copy()->addMinutes($sla->response_minutes) : null,
                    'resolution_due_at' => $sla ? $ticket->created_at->copy()->addMinutes($sla->resolution_minutes) : null,
                ]);
                $this->history($ticket, $actor, TicketHistory::PRIORITY_CHANGED, $oldPriority->value, $priority->value);
            }

            $categoryChanged = $ticket->category_id !== $categoryId || $ticket->subcategory_id !== $subcategoryId;
            $ticket->fill(['category_id' => $categoryId, 'subcategory_id' => $subcategoryId])->save();

            if ($categoryChanged) {
                $ticket->load(['category:id,name', 'subcategory:id,name']);
                $newCategory = trim($ticket->category->name.($ticket->subcategory ? ' / '.$ticket->subcategory->name : ''));
                $this->history($ticket, $actor, TicketHistory::CATEGORY_CHANGED, $oldCategory, $newCategory);
            }

            if ($priority !== $oldPriority || $categoryChanged) {
                $this->audit->log('ticket.reclassified', $ticket, "{$ticket->ticket_number}: klasifikasi diubah",
                    ['priority' => $oldPriority->value, 'category' => $oldCategory],
                    ['priority' => $priority->value, 'category' => $newCategory ?? $oldCategory]);
            }

            return $ticket;
        });
    }

    public function history(Ticket $ticket, ?User $actor, string $action, ?string $old = null, ?string $new = null, ?string $note = null): TicketHistory
    {
        return TicketHistory::create([
            'ticket_id' => $ticket->id,
            'user_id' => $actor?->id,
            'action' => $action,
            'old_value' => $old,
            'new_value' => $new,
            'note' => $note,
        ]);
    }
}
