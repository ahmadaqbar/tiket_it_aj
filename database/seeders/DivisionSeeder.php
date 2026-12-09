<?php

namespace Database\Seeders;

use App\Models\Division;
use Illuminate\Database\Seeder;

/** Daftar divisi awal untuk Lapor Cepat. Aman dijalankan ulang; perubahan admin tidak ditimpa. */
class DivisionSeeder extends Seeder
{
    public const DEFAULTS = [
        'Front Office', 'Housekeeping', 'Food & Beverage', 'Kitchen', 'Accounting / Finance',
        'HR & GA', 'Engineering / Maintenance', 'Security', 'Sales & Marketing', 'Management', 'Lainnya',
    ];

    public function run(): void
    {
        if (Division::query()->exists()) {
            return;
        }
        foreach (self::DEFAULTS as $i => $name) {
            Division::create(['name' => $name, 'sort_order' => ($i + 1) * 10, 'is_active' => true]);
        }
    }
}
