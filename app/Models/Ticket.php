<?php

namespace App\Models;

use App\Enums\TicketPriority;
use App\Enums\TicketSource;
use App\Enums\TicketStatus;
use Illuminate\Database\Eloquent\Builder;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Support\Str;

/**
 * URL memakai public_id (ULID), bukan id auto-increment, agar tiket tidak dapat ditebak.
 * Otorisasi tetap melalui TicketPolicy.
 */
class Ticket extends Model
{
    use SoftDeletes;

    protected $fillable = [
        'user_id', 'unit_id', 'category_id', 'subcategory_id', 'title', 'description',
        'priority', 'status', 'assigned_to', 'source', 'sla_policy_id',
        'response_due_at', 'resolution_due_at',
        'guest_name', 'guest_division_id', 'guest_phone',
    ];

    /** Hash kode pelacakan tidak pernah ikut serialisasi. */
    protected $hidden = ['tracking_code_hash'];

    protected function casts(): array
    {
        return [
            'priority' => TicketPriority::class,
            'status' => TicketStatus::class,
            'source' => TicketSource::class,
            'response_due_at' => 'datetime',
            'resolution_due_at' => 'datetime',
            'first_response_at' => 'datetime',
            'resolved_at' => 'datetime',
            'closed_at' => 'datetime',
            'reopened_count' => 'integer',
        ];
    }

    protected static function booted(): void
    {
        static::creating(function (Ticket $ticket) {
            $ticket->public_id ??= (string) Str::ulid();
        });
    }

    public function getRouteKeyName(): string
    {
        return 'public_id';
    }

    public function reporter(): BelongsTo
    {
        return $this->belongsTo(User::class, 'user_id')->withTrashed();
    }

    public function guestDivision(): BelongsTo
    {
        return $this->belongsTo(Division::class, 'guest_division_id');
    }

    /** Tiket Lapor Cepat: dibuat tanpa akun (identitas pelapor di kolom guest_*). */
    public function isGuest(): bool
    {
        return $this->user_id === null;
    }

    /** Nama pelapor untuk tampilan IT, ekspor, dan laporan — akun maupun tanpa akun. */
    public function reporterName(): string
    {
        if (! $this->isGuest()) {
            return $this->reporter?->name ?? '-';
        }
        $division = $this->guestDivision?->name;

        return trim(($this->guest_name ?? 'Tamu').($division ? " ({$division})" : ''));
    }

    public function assignee(): BelongsTo
    {
        return $this->belongsTo(User::class, 'assigned_to')->withTrashed();
    }

    public function unit(): BelongsTo
    {
        return $this->belongsTo(Unit::class);
    }

    public function category(): BelongsTo
    {
        return $this->belongsTo(Category::class);
    }

    public function subcategory(): BelongsTo
    {
        return $this->belongsTo(Subcategory::class);
    }

    public function slaPolicy(): BelongsTo
    {
        return $this->belongsTo(SlaPolicy::class);
    }

    public function attachments(): HasMany
    {
        return $this->hasMany(TicketAttachment::class);
    }

    public function replies(): HasMany
    {
        return $this->hasMany(TicketReply::class)->orderBy('created_at')->orderBy('id');
    }

    public function assignments(): HasMany
    {
        return $this->hasMany(TicketAssignment::class)->orderBy('created_at')->orderBy('id');
    }

    public function isClosed(): bool
    {
        return $this->status === TicketStatus::CLOSED;
    }

    public function isOverdue(): bool
    {
        return $this->status->isOpen() && $this->resolution_due_at !== null && $this->resolution_due_at->isPast();
    }

    public function histories(): HasMany
    {
        return $this->hasMany(TicketHistory::class)->orderBy('created_at')->orderBy('id');
    }

    public function scopeOwnedBy(Builder $query, User $user): Builder
    {
        return $query->where('user_id', $user->id);
    }

    public function scopeOpen(Builder $query): Builder
    {
        return $query->whereIn('status', TicketStatus::openValues());
    }

    public function scopeDone(Builder $query): Builder
    {
        return $query->whereIn('status', TicketStatus::doneValues());
    }

    public function scopeSearch(Builder $query, ?string $term): Builder
    {
        if ($term === null || trim($term) === '') {
            return $query;
        }
        $term = trim($term);

        return $query->where(fn (Builder $q) => $q
            ->where('ticket_number', 'like', "%{$term}%")
            ->orWhere('title', 'like', "%{$term}%"));
    }
}
