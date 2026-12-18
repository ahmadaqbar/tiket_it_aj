<?php

namespace App\Http\Controllers\Guest;

use App\Http\Controllers\Controller;
use App\Http\Requests\GuestTicketRequest;
use App\Models\Category;
use App\Models\Division;
use App\Models\Unit;
use App\Services\AttachmentService;
use App\Services\SettingService;
use App\Services\TicketService;
use App\Support\GuestTicketAccess;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\View\View;

/**
 * Lapor Cepat: scan QR unit → isi Nama + Divisi + kendala → nomor tiket & kode pelacakan. Tanpa login.
 * Unit selalu diambil dari token QR, tidak pernah dari input form.
 */
class GuestReportController extends Controller
{
    public function __construct(private readonly SettingService $settings) {}

    public function create(Request $request, string $token, AttachmentService $attachments): View|RedirectResponse
    {
        if ($redirect = $this->guard($request, $token)) {
            return $redirect;
        }

        return view('guest.report', [
            'unit' => $this->unit($token),
            'token' => $token,
            'divisions' => Division::active()->ordered()->get(['id', 'name']),
            // Tanpa subkategori: pelapor awam cukup memilih jenis kendala; detail diklasifikasikan Tim IT.
            'categories' => Category::active()->ordered()->with(['subcategories' => fn ($q) => $q->active()])->get(),
            'phoneRequired' => (bool) $this->settings->get('guest_report.phone_required', false),
            'maxPhotos' => AttachmentService::GUEST_MAX_PHOTOS,
            'maxKb' => $attachments->maxKilobytes(),
        ]);
    }

    public function store(GuestTicketRequest $request, string $token, TicketService $tickets): RedirectResponse
    {
        if ($redirect = $this->guard($request, $token)) {
            return $redirect;
        }
        $unit = $this->unit($token);

        [$ticket, $code] = $tickets->createGuest(
            ['unit_id' => $unit->id] + $request->safe()->except(['photos', 'website']),
            $request->file('photos', []),
        );

        GuestTicketAccess::grant($request, $ticket);

        // Kode pelacakan hanya ditampilkan sekali (flash), tidak pernah disimpan dalam bentuk asli.
        return redirect()->route('guest.report.done')->with('guest_created', [
            'public_id' => $ticket->public_id,
            'ticket_number' => $ticket->ticket_number,
            'tracking_code' => $code,
            'unit' => $unit->label(),
        ]);
    }

    public function done(Request $request): View|RedirectResponse
    {
        $created = $request->session()->get('guest_created');
        if (! is_array($created)) {
            return redirect()->route('guest.status.form');
        }

        return view('guest.done', ['created' => $created]);
    }

    private function guard(Request $request, string $token): ?RedirectResponse
    {
        abort_unless(preg_match('/^[a-f0-9]{48}$/', $token) === 1, 404);
        $unit = $this->unit($token);
        abort_unless($unit && $unit->is_active, 404, 'QR Code tidak valid atau unit sudah tidak aktif.');

        // Pengguna yang sudah login & bila fitur dimatikan: alur lama (login → form laporan akun).
        if ($request->user() || ! $this->settings->get('guest_report.enabled', true)) {
            return redirect()->route('qr.show', $token);
        }

        return null;
    }

    private function unit(string $token): ?Unit
    {
        return once(fn () => Unit::query()->where('qr_token', $token)->first());
    }
}
