<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Builder;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Category extends Model
{
    protected $fillable = ['name', 'description', 'sort_order', 'is_active'];

    protected function casts(): array
    {
        return ['is_active' => 'boolean', 'sort_order' => 'integer'];
    }

    public function subcategories(): HasMany
    {
        return $this->hasMany(Subcategory::class)->orderBy('sort_order')->orderBy('name');
    }

    public function tickets(): HasMany
    {
        return $this->hasMany(Ticket::class);
    }

    /**
     * Label pilihan untuk pelapor awam, mis. "Hardware (PC, laptop, printer…)".
     * Memakai keterangan kategori; bila kosong, 3 subkategori aktif pertama (relasi harus sudah dimuat).
     */
    public function labelWithExamples(): string
    {
        $examples = filled($this->description)
            ? $this->description
            : ($this->relationLoaded('subcategories') ? $this->subcategories->where('is_active', true)->take(3)->pluck('name')->implode(', ') : '');

        return $examples !== '' ? "{$this->name} ({$examples})" : $this->name;
    }

    public function scopeActive(Builder $query): Builder
    {
        return $query->where('is_active', true);
    }

    public function scopeOrdered(Builder $query): Builder
    {
        return $query->orderBy('sort_order')->orderBy('name');
    }

    /** Kategori yang sudah dipakai tiket historis tidak boleh dihapus. */
    public function isInUse(): bool
    {
        return $this->tickets()->withTrashed()->exists();
    }
}
