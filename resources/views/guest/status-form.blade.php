<x-layouts::guest title="Cek Status Tiket">
    <x-flash />
    <div class="card p-6">
        <h2 class="text-base font-semibold text-gray-900">Cek Status Tiket</h2>
        <p class="mt-1 text-sm text-gray-500">Untuk laporan yang dibuat lewat <strong>Lapor Cepat</strong> (tanpa login).</p>

        <form method="POST" action="{{ route('guest.status.lookup') }}" class="mt-5 space-y-4">
            @csrf
            <x-form.input name="ticket_number" label="Nomor Tiket" required maxlength="40" :value="$ticketNumber" placeholder="IT-XXX-YYYYMMDD-001" class="font-mono uppercase" autocomplete="off" />
            <x-form.input name="tracking_code" label="Kode Pelacakan" required maxlength="20" placeholder="8 karakter" class="font-mono uppercase tracking-widest" autocomplete="off" autocapitalize="characters" />
            <button type="submit" class="btn-primary w-full justify-center">Cek Status</button>
        </form>
        <p class="mt-4 text-xs text-gray-500">Lupa kode pelacakan? Hubungi Tim IT dan sebutkan nomor tiket serta nama Anda.</p>
    </div>

    @if ($recent->isNotEmpty())
        <div class="card mt-4 p-5">
            <h3 class="text-sm font-semibold text-gray-900">Tiket di perangkat ini</h3>
            <ul class="mt-3 divide-y divide-gray-100">
                @foreach ($recent as $t)
                    <li class="py-2">
                        <a href="{{ route('guest.status.show', $t) }}" class="flex items-center justify-between gap-3 text-sm hover:text-brand-700">
                            <span class="min-w-0"><span class="block font-mono text-xs text-gray-500">{{ $t->ticket_number }}</span><span class="block truncate">{{ $t->title }}</span></span>
                            <x-status-badge :status="$t->status" />
                        </a>
                    </li>
                @endforeach
            </ul>
        </div>
    @endif

    <p class="mt-4 text-center text-xs text-gray-500">Punya akun? <a href="{{ route('login') }}" class="font-medium text-brand-700 hover:underline">Masuk</a></p>
</x-layouts::guest>
