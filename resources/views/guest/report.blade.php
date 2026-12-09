@php
    $categoryData = $categories->map(fn ($c) => [
        'id' => $c->id,
        'name' => $c->name,
        'subs' => $c->subcategories->map(fn ($s) => ['id' => $s->id, 'name' => $s->name])->values(),
    ])->values();
@endphp
<x-layouts::guest :title="'Lapor Cepat · '.$unit->code" wide>
    <form method="POST" action="{{ route('guest.report.store', $token) }}" enctype="multipart/form-data"
          class="card space-y-5 p-5 sm:p-6"
          x-data="guestReport(@js($categoryData), '{{ old('category_id') }}', '{{ old('subcategory_id') }}', {{ $maxPhotos }}, {{ $maxKb }})"
          x-init="restoreIdentity()" @submit="rememberIdentity(); submitting = true">
        @csrf

        <div>
            <h2 class="text-base font-semibold text-gray-900">Lapor Cepat</h2>
            <p class="mt-1 text-sm text-gray-500">Tanpa login. Setelah dikirim Anda mendapat <strong>nomor tiket</strong> dan <strong>kode pelacakan</strong>.</p>
        </div>

        <div class="flex items-center gap-2 rounded-lg bg-brand-50 px-3 py-2 text-sm text-brand-800">
            <x-icon name="building" class="h-4 w-4 shrink-0" /> <span>Unit: <strong>{{ $unit->label() }}</strong></span>
        </div>

        @if ($errors->any())
            <div class="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800" role="alert">Periksa kembali isian yang ditandai.</div>
        @endif

        {{-- Honeypot anti-bot: tidak terlihat oleh pengguna. --}}
        <div class="hidden" aria-hidden="true"><label>Website <input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>

        <fieldset class="grid gap-4 sm:grid-cols-2">
            <legend class="sr-only">Identitas pelapor</legend>
            <x-form.input name="guest_name" label="Nama Pelapor" required maxlength="100" autocomplete="name" x-ref="name" placeholder="Nama lengkap" />
            <x-form.select name="guest_division_id" label="Divisi" required placeholder="Pilih divisi…" x-ref="division"
                :options="$divisions->pluck('name', 'id')->all()" />
            <div class="sm:col-span-2">
                <x-form.input name="guest_phone" :label="'No. HP / WhatsApp'.($phoneRequired ? '' : ' (opsional)')" :required="$phoneRequired"
                    type="tel" inputmode="tel" maxlength="20" autocomplete="tel" x-ref="phone" placeholder="08xxxxxxxxxx"
                    hint="Agar Tim IT dapat menghubungi Anda bila perlu." />
            </div>
        </fieldset>

        <div class="grid gap-4 sm:grid-cols-2">
            <div>
                <label for="category_id" class="form-label">Jenis Kendala <span class="text-red-500">*</span></label>
                <select id="category_id" name="category_id" class="form-input" x-model="categoryId" @change="subcategoryId = ''" required>
                    <option value="">Pilih…</option>
                    @foreach ($categories as $category)
                        <option value="{{ $category->id }}">{{ $category->name }}</option>
                    @endforeach
                </select>
                @error('category_id')<p class="form-error">{{ $message }}</p>@enderror
            </div>
            <div>
                <label for="subcategory_id" class="form-label">Detail <span class="font-normal text-gray-400">(opsional)</span></label>
                <select id="subcategory_id" name="subcategory_id" class="form-input" x-model="subcategoryId" :disabled="subs.length === 0">
                    <option value="">—</option>
                    <template x-for="sub in subs" :key="sub.id">
                        <option :value="sub.id" x-text="sub.name" :selected="String(sub.id) === String(subcategoryId)"></option>
                    </template>
                </select>
                @error('subcategory_id')<p class="form-error">{{ $message }}</p>@enderror
            </div>
        </div>

        <x-form.input name="title" label="Judul Singkat (opsional)" maxlength="150" placeholder="Contoh: Printer kasir tidak bisa mencetak" />

        <div>
            <label for="description" class="form-label">Jelaskan Kendala <span class="text-red-500">*</span></label>
            <textarea id="description" name="description" rows="4" required minlength="10" maxlength="5000" class="form-input"
                      placeholder="Apa yang terjadi? Perangkat/lokasi mana? Pesan error yang muncul?">{{ old('description') }}</textarea>
            @error('description')<p class="form-error">{{ $message }}</p>@enderror
        </div>

        <div>
            <label for="photos" class="form-label">Foto <span class="font-normal text-gray-400">(opsional, maks. {{ $maxPhotos }})</span></label>
            <input id="photos" type="file" name="photos[]" multiple accept="image/jpeg,image/png,image/webp" @change="pickFiles($event)"
                   class="block w-full text-sm text-gray-600 file:mr-3 file:rounded-lg file:border-0 file:bg-gray-100 file:px-4 file:py-2 file:text-sm file:font-medium hover:file:bg-gray-200">
            <p class="form-hint">JPG, PNG, atau WEBP, maks. {{ number_format($maxKb / 1024, 0) }} MB per foto.</p>
            <ul class="mt-2 space-y-1 text-xs" x-show="files.length" x-cloak>
                <template x-for="f in files" :key="f.name">
                    <li :class="f.tooBig ? 'text-red-600' : 'text-gray-600'" x-text="f.name + ' (' + f.size + ')' + (f.tooBig ? ' — terlalu besar' : '')"></li>
                </template>
            </ul>
            <p class="form-error" x-show="tooMany" x-cloak>Maksimal {{ $maxPhotos }} foto.</p>
            @error('photos')<p class="form-error">{{ $message }}</p>@enderror
            @foreach ($errors->get('photos.*') as $messages)
                <p class="form-error">{{ $messages[0] }}</p>
            @endforeach
        </div>

        <label class="flex items-start gap-2 text-xs text-gray-500">
            <input type="checkbox" x-model="remember" class="mt-0.5 rounded border-gray-300 text-brand-700">
            Ingat nama & divisi saya di perangkat ini (jangan dicentang pada perangkat bersama).
        </label>

        <div class="flex flex-col-reverse gap-2 border-t border-gray-100 pt-5 sm:flex-row">
            <a href="{{ route('qr.show', $token) }}" class="btn-secondary">Kembali</a>
            <button type="submit" class="btn-primary py-3 sm:ml-auto sm:py-2" :disabled="submitting || hasFileError">
                <span x-show="!submitting">Kirim Laporan</span>
                <span x-cloak x-show="submitting">Mengirim…</span>
            </button>
        </div>
    </form>

    @push('scripts')
        <script>
            function guestReport(categories, categoryId, subcategoryId, maxFiles, maxKb) {
                const KEY = 'lapor-cepat-identitas';
                return {
                    categories, categoryId, subcategoryId, files: [], tooMany: false, submitting: false, remember: false,
                    get subs() {
                        const c = this.categories.find(c => String(c.id) === String(this.categoryId));
                        return c ? c.subs : [];
                    },
                    get hasFileError() { return this.tooMany || this.files.some(f => f.tooBig); },
                    pickFiles(e) {
                        const list = Array.from(e.target.files || []);
                        this.tooMany = list.length > maxFiles;
                        this.files = list.map(f => ({
                            name: f.name,
                            size: f.size >= 1048576 ? (f.size / 1048576).toFixed(1) + ' MB' : Math.ceil(f.size / 1024) + ' KB',
                            tooBig: f.size > maxKb * 1024,
                        }));
                    },
                    restoreIdentity() {
                        let saved = null;
                        try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
                        if (!saved) return;
                        this.remember = true;
                        const set = (el, v) => { if (el && !el.value && v) el.value = v; };
                        set(this.$refs.name, saved.name); set(this.$refs.division, saved.division); set(this.$refs.phone, saved.phone);
                    },
                    rememberIdentity() {
                        try {
                            if (this.remember) {
                                localStorage.setItem(KEY, JSON.stringify({ name: this.$refs.name?.value, division: this.$refs.division?.value, phone: this.$refs.phone?.value }));
                            } else {
                                localStorage.removeItem(KEY);
                            }
                        } catch (e) {}
                    },
                };
            }
        </script>
    @endpush
</x-layouts::guest>
