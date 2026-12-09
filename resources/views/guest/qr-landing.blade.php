<x-layouts::guest :title="'Lapor Kendala IT · '.$unit->code">
    <div class="card p-6">
        <div class="flex items-center gap-2 rounded-lg bg-brand-50 px-3 py-2 text-sm text-brand-800">
            <x-icon name="building" class="h-4 w-4 shrink-0" /> <span>Unit: <strong>{{ $unit->label() }}</strong></span>
        </div>
        <h2 class="mt-5 text-base font-semibold text-gray-900">Ada kendala IT?</h2>
        <p class="mt-1 text-sm text-gray-500">Laporkan langsung tanpa login. Anda akan menerima nomor tiket dan kode untuk memantau status.</p>

        <div class="mt-5 space-y-2">
            <a href="{{ route('guest.report.create', $token) }}" class="btn-primary w-full justify-center py-3 text-base">
                <x-icon name="plus" class="h-5 w-5" /> Lapor Cepat
            </a>
            <a href="{{ route('guest.status.form') }}" class="btn-secondary w-full justify-center">
                <x-icon name="search" class="h-4 w-4" /> Cek Status Tiket
            </a>
        </div>

        <div class="mt-6 border-t border-gray-100 pt-4 text-center text-xs text-gray-500">
            Punya akun? <a href="{{ route('login') }}" class="font-medium text-brand-700 hover:underline">Masuk</a> untuk melapor & melihat semua tiket Anda.
        </div>
    </div>
</x-layouts::guest>
