<?php

namespace App\Support;

use App\Models\Ticket;
use Illuminate\Http\Request;

/**
 * Daftar tiket Lapor Cepat yang boleh dilihat di sesi browser ini.
 * Tiket masuk ke daftar hanya setelah dibuat dari browser ini atau setelah nomor tiket + kode pelacakan diverifikasi.
 */
class GuestTicketAccess
{
    private const KEY = 'guest_tickets';

    private const MAX = 20;

    public static function grant(Request $request, Ticket $ticket): void
    {
        $ids = array_values(array_diff($request->session()->get(self::KEY, []), [$ticket->id]));
        $ids[] = $ticket->id;
        $request->session()->put(self::KEY, array_slice($ids, -self::MAX));
    }

    public static function allows(Request $request, Ticket $ticket): bool
    {
        return $ticket->isGuest() && in_array($ticket->id, $request->session()->get(self::KEY, []), true);
    }

    /** @return array<int> */
    public static function ids(Request $request): array
    {
        return $request->session()->get(self::KEY, []);
    }

    public static function revoke(Request $request, Ticket $ticket): void
    {
        $request->session()->put(self::KEY, array_values(array_diff($request->session()->get(self::KEY, []), [$ticket->id])));
    }
}
