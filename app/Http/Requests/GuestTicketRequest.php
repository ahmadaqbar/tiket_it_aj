<?php

namespace App\Http\Requests;

use App\Services\AttachmentService;
use App\Services\SettingService;
use Illuminate\Foundation\Http\FormRequest;
use Illuminate\Support\Str;
use Illuminate\Validation\Rule;

/** Form Lapor Cepat (tanpa login). Unit TIDAK diambil dari input, melainkan dari token QR di URL. */
class GuestTicketRequest extends FormRequest
{
    public function authorize(): bool
    {
        return true;
    }

    protected function prepareForValidation(): void
    {
        $description = trim((string) $this->input('description'));
        $title = trim((string) $this->input('title'));

        $this->merge([
            'guest_name' => Str::squish((string) $this->input('guest_name')),
            'guest_phone' => $this->filled('guest_phone') ? trim((string) $this->input('guest_phone')) : null,
            'description' => $description,
            // Judul opsional: bila kosong diambil dari awal deskripsi.
            'title' => $title !== '' ? $title : Str::limit(Str::squish($description), 80, '…'),
            'subcategory_id' => $this->filled('subcategory_id') ? $this->input('subcategory_id') : null,
        ]);
    }

    public function rules(): array
    {
        $phoneRequired = (bool) app(SettingService::class)->get('guest_report.phone_required', false);

        return [
            'guest_name' => ['required', 'string', 'min:2', 'max:100'],
            'guest_division_id' => ['required', 'integer', Rule::exists('divisions', 'id')->where('is_active', true)],
            'guest_phone' => [$phoneRequired ? 'required' : 'nullable', 'string', 'max:20', 'regex:/^\+?[0-9\s\-()]{8,20}$/'],
            'title' => ['required', 'string', 'min:5', 'max:150'],
            'category_id' => ['required', 'integer', Rule::exists('categories', 'id')->where('is_active', true)],
            'subcategory_id' => ['nullable', 'integer', Rule::exists('subcategories', 'id')
                ->where('is_active', true)
                ->where('category_id', (int) $this->input('category_id'))],
            'description' => ['required', 'string', 'min:10', 'max:5000'],
            // Honeypot anti-bot: harus kosong.
            'website' => ['prohibited'],
            ...app(AttachmentService::class)->guestPhotoRules(),
        ];
    }

    public function attributes(): array
    {
        return [
            'guest_name' => 'nama pelapor', 'guest_division_id' => 'divisi', 'guest_phone' => 'No. HP/WA',
            'title' => 'judul laporan', 'category_id' => 'kategori', 'subcategory_id' => 'subkategori',
            'description' => 'deskripsi kendala', 'photos' => 'foto', 'photos.*' => 'foto',
        ];
    }

    public function messages(): array
    {
        return [
            'guest_phone.regex' => 'No. HP/WA hanya boleh berisi angka (8–20 digit), mis. 0812xxxxxxx.',
            'subcategory_id.exists' => 'Subkategori tidak sesuai dengan kategori yang dipilih.',
            'website.prohibited' => 'Permintaan tidak dapat diproses.',
            ...AttachmentService::guestPhotoMessages(),
        ];
    }
}
