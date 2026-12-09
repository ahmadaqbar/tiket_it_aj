<?php

namespace App\Http\Controllers;

use App\Models\Unit;
use App\Services\SettingService;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\View\View;

/**
 * Alur QR: scan → halaman pilihan (Lapor Cepat tanpa login / Masuk / Cek Status) → form laporan dengan unit terisi.
 * QR hanya mengidentifikasi unit; tidak pernah memberi akses ke tiket yang sudah ada.
 */
class QrController extends Controller
{
    public function show(Request $request, string $token, SettingService $settings): RedirectResponse|View
    {
        abort_unless(preg_match('/^[a-f0-9]{48}$/', $token) === 1, 404);
        $unit = Unit::query()->where('qr_token', $token)->first();
        abort_unless($unit && $unit->is_active, 404, 'QR Code tidak valid atau unit sudah tidak aktif.');

        $request->session()->put('qr_unit_id', $unit->id);
        $request->session()->put('qr_unit_name', $unit->label());

        $user = $request->user();
        if (! $user) {
            if ($settings->get('guest_report.enabled', true)) {
                // Bila memilih "Masuk", setelah login user kembali ke URL QR ini lalu ke form laporan akun.
                $request->session()->put('url.intended', route('qr.show', $token));

                return view('guest.qr-landing', ['unit' => $unit, 'token' => $token]);
            }

            // Lapor Cepat dimatikan: alur lama, wajib login.
            return redirect()->guest(route('login'));
        }

        if ($user->isItStaff()) {
            $request->session()->forget(['qr_unit_id', 'qr_unit_name']);

            return redirect()->route('it.tickets.index', ['unit_id' => $unit->id])
                ->with('status', "QR unit {$unit->label()}: menampilkan tiket unit tersebut.");
        }

        if (! $user->load('units')->activeUnits()->contains('id', $unit->id)) {
            $request->session()->forget(['qr_unit_id', 'qr_unit_name']);

            return redirect()->route('user.tickets.create')
                ->with('warning', "Anda tidak terdaftar di unit {$unit->label()}. Silakan pilih unit Anda atau hubungi IT Admin.");
        }

        return redirect()->route('user.tickets.create')
            ->with('status', "Laporan untuk unit {$unit->label()}.");
    }
}
