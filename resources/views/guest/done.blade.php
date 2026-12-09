<x-layouts::guest title="Laporan Terkirim">
    <div class="card p-6" x-data="{ copied: false, copy() { navigator.clipboard?.writeText(@js("Nomor tiket: {$created['ticket_number']}\nKode pelacakan: {$created['tracking_code']}\n".route('guest.status.form'))).then(() => this.copied = true) } }">
        <div class="flex h-12 w-12 items-center justify-center rounded-full bg-green-100 text-green-700"><x-icon name="check" class="h-6 w-6" /></div>
        <h2 class="mt-4 text-base font-semibold text-gray-900">Laporan berhasil dikirim</h2>
        <p class="mt-1 text-sm text-gray-500">Tim IT sudah menerima laporan Anda untuk unit {{ $created['unit'] }}.</p>

        <dl class="mt-5 space-y-3 rounded-xl border-2 border-dashed border-brand-200 bg-brand-50/50 p-4">
            <div>
                <dt class="text-xs font-semibold tracking-wide text-gray-500 uppercase">Nomor Tiket</dt>
                <dd class="mt-0.5 font-mono text-lg font-bold text-gray-900 select-all">{{ $created['ticket_number'] }}</dd>
            </div>
            <div>
                <dt class="text-xs font-semibold tracking-wide text-gray-500 uppercase">Kode Pelacakan</dt>
                <dd class="mt-0.5 font-mono text-2xl font-bold tracking-[0.25em] text-brand-800 select-all">{{ $created['tracking_code'] }}</dd>
            </div>
        </dl>

        <p class="mt-3 rounded-lg bg-amber-50 px-3 py-2 text-xs text-amber-800">
            <strong>Simpan kode pelacakan ini</strong> (foto layar / salin). Kode hanya ditampilkan sekali dan diperlukan untuk mengecek status dari perangkat lain.
        </p>

        <div class="mt-5 space-y-2">
            <button type="button" class="btn-secondary w-full justify-center" @click="copy()">
                <span x-show="!copied">Salin Nomor & Kode</span><span x-cloak x-show="copied">Tersalin ✓</span>
            </button>
            <a href="{{ route('guest.status.show', $created['public_id']) }}" class="btn-primary w-full justify-center">Lihat Status Tiket</a>
        </div>
    </div>
</x-layouts::guest>
