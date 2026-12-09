<?php

namespace App\Http\Controllers\Guest;

use App\Http\Controllers\Controller;
use App\Models\Ticket;
use App\Models\TicketAttachment;
use App\Models\TicketHistory;
use App\Services\AttachmentService;
use App\Services\TicketReplyService;
use App\Support\GuestTicketAccess;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\Storage;
use Illuminate\View\View;
use Symfony\Component\HttpFoundation\StreamedResponse;

/**
 * Cek Status tiket Lapor Cepat: nomor tiket + kode pelacakan → status, balasan IT, tambah informasi/foto.
 * Tidak pernah menampilkan catatan internal, lampiran internal, nama staf IT, atau data pelapor lain.
 */
class GuestStatusController extends Controller
{
    /** Riwayat yang ditampilkan kepada pelapor tanpa akun. */
    private const VISIBLE_ACTIONS = [
        TicketHistory::CREATED, TicketHistory::STATUS_CHANGED, TicketHistory::REPLIED,
        TicketHistory::REOPENED, TicketHistory::AUTO_CLOSED, TicketHistory::CONFIRMED,
    ];

    public function form(Request $request): View
    {
        $recent = Ticket::query()->whereIn('id', GuestTicketAccess::ids($request))
            ->latest()->get(['id', 'public_id', 'ticket_number', 'title', 'status', 'created_at']);

        return view('guest.status-form', ['recent' => $recent, 'ticketNumber' => $request->query('no')]);
    }

    public function lookup(Request $request): RedirectResponse
    {
        $request->merge([
            'ticket_number' => strtoupper(trim((string) $request->input('ticket_number'))),
            'tracking_code' => strtoupper(preg_replace('/[\s-]+/', '', (string) $request->input('tracking_code'))),
        ]);
        $data = $request->validate([
            'ticket_number' => ['required', 'string', 'max:40'],
            'tracking_code' => ['required', 'string', 'max:20'],
        ], [], ['ticket_number' => 'nomor tiket', 'tracking_code' => 'kode pelacakan']);

        $ticket = Ticket::query()->where('ticket_number', $data['ticket_number'])
            ->whereNull('user_id')->whereNotNull('tracking_code_hash')->first();

        // Hash tetap diperiksa walau tiket tidak ada, agar waktu respons tidak membocorkan keberadaan nomor tiket.
        $valid = Hash::check($data['tracking_code'], $ticket?->tracking_code_hash ?? '$2y$12$'.str_repeat('a', 53));
        if (! $ticket || ! $valid) {
            return back()->withInput($request->only('ticket_number'))
                ->withErrors(['tracking_code' => 'Nomor tiket atau kode pelacakan salah.']);
        }

        GuestTicketAccess::grant($request, $ticket);

        return redirect()->route('guest.status.show', $ticket);
    }

    public function show(Request $request, Ticket $ticket, AttachmentService $attachments): View|RedirectResponse
    {
        if (! GuestTicketAccess::allows($request, $ticket)) {
            return redirect()->route('guest.status.form', ['no' => $ticket->isGuest() ? $ticket->ticket_number : null]);
        }

        $ticket->load([
            'unit', 'category', 'subcategory', 'guestDivision',
            'attachments' => fn ($q) => $q->whereNull('ticket_reply_id')->where('visibility', TicketAttachment::VISIBILITY_PUBLIC)->orderBy('id'),
            'replies' => fn ($q) => $q->public(),
            'replies.attachments' => fn ($q) => $q->where('visibility', TicketAttachment::VISIBILITY_PUBLIC),
            'histories' => fn ($q) => $q->whereIn('action', self::VISIBLE_ACTIONS),
        ]);

        return view('guest.status', [
            'ticket' => $ticket,
            'maxPhotos' => AttachmentService::GUEST_MAX_PHOTOS,
            'maxKb' => $attachments->maxKilobytes(),
        ]);
    }

    public function reply(Request $request, Ticket $ticket, TicketReplyService $replies): RedirectResponse
    {
        abort_unless(GuestTicketAccess::allows($request, $ticket), 404);

        $request->merge(['message' => trim((string) $request->input('message'))]);
        $data = $request->validate([
            'message' => ['required', 'string', 'min:2', 'max:3000'],
            'website' => ['prohibited'],
            ...app(AttachmentService::class)->guestPhotoRules(),
        ], AttachmentService::guestPhotoMessages(), ['message' => 'informasi tambahan', 'photos' => 'foto', 'photos.*' => 'foto']);

        $replies->addFromGuest($ticket, $data['message'], $request->file('photos', []));

        return redirect()->route('guest.status.show', $ticket)->with('success', 'Informasi tambahan terkirim ke Tim IT.');
    }

    public function attachment(Request $request, Ticket $ticket, TicketAttachment $attachment): StreamedResponse
    {
        abort_unless(GuestTicketAccess::allows($request, $ticket), 404);
        abort_unless($attachment->ticket_id === $ticket->id && ! $attachment->isInternal(), 404);
        // Lampiran yang menempel pada balasan internal tidak pernah dapat diunduh.
        if ($attachment->ticket_reply_id) {
            abort_unless($attachment->reply()->public()->exists(), 404);
        }

        $disk = Storage::disk(AttachmentService::DISK);
        abort_unless($disk->exists($attachment->stored_path), 404);
        $headers = ['Content-Type' => $attachment->mime_type, 'X-Content-Type-Options' => 'nosniff', 'Cache-Control' => 'private, max-age=0, no-store'];

        return $attachment->isImage() && $request->boolean('inline')
            ? $disk->response($attachment->stored_path, $attachment->original_name, $headers, 'inline')
            : $disk->download($attachment->stored_path, $attachment->original_name, $headers);
    }

    /** Menghapus tiket dari daftar di browser ini (mis. perangkat bersama di unit). */
    public function forget(Request $request, Ticket $ticket): RedirectResponse
    {
        GuestTicketAccess::revoke($request, $ticket);

        return redirect()->route('guest.status.form')->with('status', "Tiket {$ticket->ticket_number} dihapus dari perangkat ini.");
    }
}
