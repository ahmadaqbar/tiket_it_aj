@php
    $fileUrl = fn ($file, $inline = false) => route('guest.status.attachment', [$ticket, $file] + ($inline ? ['inline' => 1] : []));
@endphp
<x-layouts::guest :title="$ticket->ticket_number" wide>
    <x-flash />

    <div class="mb-3 flex items-center justify-between text-sm">
        <a href="{{ route('guest.status.form') }}" class="text-gray-500 hover:text-gray-800">&larr; Cek Status</a>
        <form method="POST" action="{{ route('guest.status.forget', $ticket) }}">@csrf
            <button type="submit" class="text-xs text-gray-500 hover:text-red-600 hover:underline">Hapus dari perangkat ini</button>
        </form>
    </div>

    <div class="space-y-4">
        <div class="card p-5 sm:p-6">
            <div class="flex flex-wrap items-center gap-2">
                <span class="font-mono text-sm font-semibold text-gray-700">{{ $ticket->ticket_number }}</span>
                <x-status-badge :status="$ticket->status" />
            </div>
            <h1 class="mt-3 text-lg font-semibold text-gray-900">{{ $ticket->title }}</h1>
            <dl class="mt-3 grid gap-x-4 gap-y-1 text-xs text-gray-500 sm:grid-cols-2">
                <div>Unit: <span class="text-gray-800">{{ $ticket->unit->label() }}</span></div>
                <div>Pelapor: <span class="text-gray-800">{{ $ticket->reporterName() }}</span></div>
                <div>Jenis: <span class="text-gray-800">{{ $ticket->category->name }}{{ $ticket->subcategory ? ' / '.$ticket->subcategory->name : '' }}</span></div>
                <div>Dilaporkan: <span class="text-gray-800">{{ $ticket->created_at->translatedFormat('d M Y H:i') }}</span></div>
                <div>Penanganan: <span class="text-gray-800">{{ $ticket->assigned_to ? 'Sudah ditangani petugas IT' : 'Menunggu petugas IT' }}</span></div>
            </dl>
            <div class="mt-4 text-sm leading-relaxed whitespace-pre-line text-gray-700">{{ $ticket->description }}</div>
            @if ($ticket->attachments->isNotEmpty())
                <x-ticket.attachment-list :files="$ticket->attachments" :url="$fileUrl" class="mt-4" />
            @endif
        </div>

        @if ($ticket->status === \App\Enums\TicketStatus::RESOLVED)
            <div class="rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-900">
                Tim IT menyatakan kendala ini sudah ditangani. Bila masih bermasalah, tuliskan di kolom informasi tambahan di bawah.
            </div>
        @endif

        <div class="card p-5 sm:p-6">
            <h2 class="mb-4 text-base font-semibold text-gray-900">Percakapan</h2>
            <x-ticket.conversation :ticket="$ticket" :url="$fileUrl" hide-staff-names />

            @if (! $ticket->isClosed())
                <form method="POST" action="{{ route('guest.status.reply', $ticket) }}" enctype="multipart/form-data" class="mt-6 space-y-3 border-t border-gray-100 pt-5"
                      x-data="{ submitting: false, tooMany: false }" @submit="submitting = true">
                    @csrf
                    <div class="hidden" aria-hidden="true"><input type="text" name="website" tabindex="-1" autocomplete="off"></div>
                    <label for="message" class="form-label">Tambah Informasi</label>
                    <textarea id="message" name="message" rows="3" required maxlength="3000" class="form-input" placeholder="Informasi tambahan untuk Tim IT…">{{ old('message') }}</textarea>
                    @error('message')<p class="form-error">{{ $message }}</p>@enderror
                    <div>
                        <input type="file" name="photos[]" multiple accept="image/jpeg,image/png,image/webp" aria-label="Foto"
                               @change="tooMany = $event.target.files.length > {{ $maxPhotos }}"
                               class="block w-full text-sm text-gray-600 file:mr-3 file:rounded-lg file:border-0 file:bg-gray-100 file:px-4 file:py-2 file:text-sm file:font-medium">
                        <p class="form-hint">Foto opsional, maks. {{ $maxPhotos }} (JPG/PNG/WEBP, {{ number_format($maxKb / 1024, 0) }} MB per foto).</p>
                        <p class="form-error" x-show="tooMany" x-cloak>Maksimal {{ $maxPhotos }} foto.</p>
                        @error('photos')<p class="form-error">{{ $message }}</p>@enderror
                        @foreach ($errors->get('photos.*') as $messages)<p class="form-error">{{ $messages[0] }}</p>@endforeach
                    </div>
                    <button type="submit" class="btn-primary" :disabled="submitting || tooMany">Kirim Informasi</button>
                </form>
            @else
                <p class="mt-5 rounded-lg bg-gray-50 px-3 py-2 text-xs text-gray-500">Tiket sudah ditutup. Silakan scan QR unit untuk membuat laporan baru bila kendala muncul kembali.</p>
            @endif
        </div>

        <div class="card p-5 sm:p-6">
            <h2 class="mb-4 text-base font-semibold text-gray-900">Riwayat</h2>
            <ol class="space-y-3 border-l border-gray-200 pl-4">
                @foreach ($ticket->histories as $history)
                    <li class="relative">
                        <span class="absolute -left-[21px] top-1.5 h-2.5 w-2.5 rounded-full bg-brand-500 ring-4 ring-white"></span>
                        <p class="text-sm font-medium text-gray-800">{{ $history->label() }}
                            @if ($history->action === \App\Models\TicketHistory::STATUS_CHANGED && $history->new_value)
                                <span class="font-normal text-gray-500">→ {{ $history->displayValue($history->new_value) }}</span>
                            @endif
                        </p>
                        <p class="text-xs text-gray-500">{{ $history->user_id ? 'Tim IT' : ($history->action === \App\Models\TicketHistory::AUTO_CLOSED ? 'Sistem' : 'Pelapor') }} · {{ $history->created_at->translatedFormat('d M Y H:i') }}</p>
                    </li>
                @endforeach
            </ol>
        </div>
    </div>
</x-layouts::guest>
