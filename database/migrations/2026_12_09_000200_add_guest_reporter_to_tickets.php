<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/**
 * Lapor Cepat: tiket boleh dibuat tanpa akun (pelapor tamu).
 *
 * Aditif & non-destruktif: kolom user_id dijadikan nullable (data lama tetap utuh, FK tetap ada),
 * dan identitas pelapor tamu disimpan di kolom baru pada tabel tickets.
 */
return new class extends Migration
{
    public function up(): void
    {
        Schema::table('tickets', function (Blueprint $table) {
            $table->unsignedBigInteger('user_id')->nullable()->change();
            $table->string('guest_name', 100)->nullable()->after('user_id');
            $table->foreignId('guest_division_id')->nullable()->after('guest_name')->constrained('divisions')->nullOnDelete();
            $table->string('guest_phone', 30)->nullable()->after('guest_division_id');
            // Hash kode pelacakan (bcrypt) — kode asli hanya ditampilkan sekali kepada pelapor.
            $table->string('tracking_code_hash')->nullable()->after('guest_phone');
        });

        Schema::table('ticket_replies', function (Blueprint $table) {
            $table->unsignedBigInteger('user_id')->nullable()->change();
        });

        Schema::table('ticket_attachments', function (Blueprint $table) {
            $table->unsignedBigInteger('user_id')->nullable()->change();
        });
    }

    /**
     * Rollback tidak mengembalikan user_id menjadi NOT NULL bila sudah ada tiket tamu,
     * karena akan gagal / merusak data. Kolom tamu dihapus.
     */
    public function down(): void
    {
        Schema::table('tickets', function (Blueprint $table) {
            $table->dropConstrainedForeignId('guest_division_id');
            $table->dropColumn(['guest_name', 'guest_phone', 'tracking_code_hash']);
        });
    }
};
