<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\Division;
use App\Services\AuditService;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Validation\Rule;

/** Master divisi untuk form Lapor Cepat (IT Admin). */
class DivisionController extends Controller
{
    public function __construct(private readonly AuditService $audit) {}

    private function validated(Request $request, ?Division $division = null): array
    {
        $request->merge(['is_active' => $request->boolean('is_active'), 'name' => trim((string) $request->input('name'))]);

        return $request->validate([
            'name' => ['required', 'string', 'max:100', Rule::unique('divisions', 'name')->ignore($division?->id)],
            'sort_order' => ['nullable', 'integer', 'min:0', 'max:9999'],
            'is_active' => ['boolean'],
        ], [], ['name' => 'nama divisi']);
    }

    public function store(Request $request): RedirectResponse
    {
        $this->authorize('access-admin');
        $data = $this->validated($request);
        $division = Division::create(['sort_order' => (int) ($data['sort_order'] ?? 0)] + $data);
        $this->audit->log('division.created', $division, "Divisi: {$division->name}", newValues: $division->only(['name', 'sort_order', 'is_active']));

        return back()->with('success', 'Divisi ditambahkan.');
    }

    public function update(Request $request, Division $division): RedirectResponse
    {
        $this->authorize('access-admin');
        $before = $division->only(['name', 'sort_order', 'is_active']);
        $division->update($this->validated($request, $division));
        $this->audit->logChanges('division.updated', $division, $before, "Divisi: {$division->name}");

        return back()->with('success', 'Divisi diperbarui.');
    }

    /** Divisi yang sudah dipakai tiket tidak dihapus (riwayat tetap utuh) — cukup dinonaktifkan. */
    public function destroy(Division $division): RedirectResponse
    {
        $this->authorize('access-admin');
        if ($division->tickets()->withTrashed()->exists()) {
            return back()->with('error', "Divisi {$division->name} sudah dipakai pada tiket. Nonaktifkan saja agar riwayat tetap utuh.");
        }
        $this->audit->log('division.deleted', $division, "Divisi: {$division->name}");
        $division->delete();

        return back()->with('success', 'Divisi dihapus.');
    }
}
