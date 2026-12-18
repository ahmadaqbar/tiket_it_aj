<?php

namespace Tests\Feature;

use App\Enums\ReplyVisibility;
use App\Enums\TicketSource;
use App\Enums\TicketStatus;
use App\Models\Division;
use App\Models\Ticket;
use App\Models\TicketAttachment;
use App\Services\SettingService;
use App\Services\TicketReplyService;
use App\Services\TicketStatusService;
use Database\Seeders\CategorySeeder;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\RateLimiter;
use Illuminate\Support\Facades\Storage;
use Illuminate\Testing\TestResponse;
use Tests\TestCase;

/**
 * Lapor Cepat: laporan tanpa login via QR + Cek Status dengan nomor tiket & kode pelacakan.
 */
class GuestReportTest extends TestCase
{
    protected function setUp(): void
    {
        parent::setUp();
        Storage::fake('local');
        RateLimiter::clear('x');
    }

    private function division(string $name = 'Front Office'): Division
    {
        return Division::where('name', $name)->firstOrFail();
    }

    private function payload(array $overrides = []): array
    {
        return array_merge([
            'guest_name' => 'Siti Aminah',
            'guest_division_id' => $this->division()->id,
            'guest_phone' => '0812 3456 7890',
            'title' => 'Printer FO tidak bisa cetak',
            'category_id' => $this->category()->id,
            'description' => 'Printer di meja FO tidak merespons sejak pagi.',
        ], $overrides);
    }

    /** @return array{0: TestResponse, 1: ?Ticket, 2: ?string} */
    private function submit(array $overrides = [], string $unitCode = 'DR'): array
    {
        $response = $this->post('/lapor/'.$this->unit($unitCode)->qr_token, $this->payload($overrides));
        $created = session('guest_created');

        return [$response, Ticket::latest('id')->first(), $created['tracking_code'] ?? null];
    }

    public function test_guest_can_report_without_login_and_gets_number_and_tracking_code(): void
    {
        $unit = $this->unit('DR');
        $this->get("/lapor/{$unit->qr_token}")->assertOk()->assertSee('DR — Driam Resort')->assertSee('Front Office');

        [$response, $ticket, $code] = $this->submit([], 'DR');

        $response->assertRedirect(route('guest.report.done'));
        $this->assertGuest();
        $this->assertNull($ticket->user_id);
        $this->assertSame(TicketSource::GUEST, $ticket->source);
        $this->assertSame($unit->id, $ticket->unit_id);
        $this->assertSame('Siti Aminah', $ticket->guest_name);
        $this->assertSame('0812 3456 7890', $ticket->guest_phone);
        $this->assertMatchesRegularExpression('/^IT-DR-\d{8}-001$/', $ticket->ticket_number, 'Format nomor tiket tidak berubah');
        $this->assertMatchesRegularExpression('/^[A-HJ-NP-Z2-9]{8}$/', $code);
        $this->assertNotSame($code, $ticket->tracking_code_hash, 'Kode disimpan dalam bentuk hash');
        $this->assertArrayNotHasKey('tracking_code_hash', $ticket->toArray());

        $this->followRedirects($response)->assertOk()->assertSee($ticket->ticket_number)->assertSee($code);
        $this->get(route('guest.report.done'))->assertRedirect(route('guest.status.form')); // kode hanya tampil sekali

        $this->assertDatabaseHas('ticket_histories', ['ticket_id' => $ticket->id, 'action' => 'CREATED', 'user_id' => null]);
        $this->assertDatabaseHas('audit_logs', ['action' => 'ticket.created', 'entity_id' => $ticket->id, 'user_id' => null]);
    }

    public function test_it_staff_is_notified_and_sees_guest_reporter_in_queue(): void
    {
        $it = $this->makeIt(['name' => 'Budi IT']);
        [, $ticket] = $this->submit();

        $this->assertSame(1, $it->notifications()->count());
        $this->actingAs($it)->get('/it/tiket')->assertOk()->assertSee('Siti Aminah (Front Office)');
        $this->actingAs($it)->get('/it/tiket?reporter=Siti')->assertSee($ticket->ticket_number);
        $this->actingAs($it)->get('/it/tiket?source=GUEST')->assertSee($ticket->ticket_number);
        $this->actingAs($it)->get("/it/tiket/{$ticket->public_id}")->assertOk()
            ->assertSee('Siti Aminah')->assertSee('0812 3456 7890')->assertSee('tanpa akun');
    }

    public function test_form_has_no_detail_field_and_categories_show_examples(): void
    {
        $this->get('/lapor/'.$this->unit('DR')->qr_token)->assertOk()
            ->assertDontSee('name="subcategory_id"', false)
            ->assertSee('Hardware (PC, laptop, printer, monitor, keyboard/mouse)');

        // Tanpa keterangan: contoh diambil dari subkategori aktif.
        $this->category()->update(['description' => null]);
        $this->get('/lapor/'.$this->unit('DR')->qr_token)->assertSee('Hardware (PC / Laptop, Printer, Monitor)');
    }

    public function test_subcategory_input_is_ignored_for_guest_reports(): void
    {
        [$response, $ticket] = $this->submit(['subcategory_id' => $this->subcategory('Hardware', 'Printer')->id]);

        $response->assertSessionHasNoErrors();
        $this->assertNull($ticket->subcategory_id, 'Subkategori diisi Tim IT lewat Klasifikasi');
    }

    public function test_category_seeder_does_not_overwrite_admin_description(): void
    {
        $this->category()->update(['description' => 'Isian admin']);
        $this->seed(CategorySeeder::class);

        $this->assertSame('Isian admin', $this->category()->fresh()->description);
    }

    public function test_unit_comes_from_qr_token_not_from_input(): void
    {
        [, $ticket] = $this->submit(['unit_id' => $this->unit('HO')->id], 'DR');

        $this->assertSame($this->unit('DR')->id, $ticket->unit_id);
    }

    public function test_name_and_division_are_required_and_phone_is_optional_by_default(): void
    {
        $this->post('/lapor/'.$this->unit('DR')->qr_token, $this->payload(['guest_name' => '', 'guest_division_id' => '', 'guest_phone' => '']))
            ->assertSessionHasErrors(['guest_name', 'guest_division_id'])
            ->assertSessionDoesntHaveErrors('guest_phone');

        [$response, $ticket] = $this->submit(['guest_phone' => '', 'title' => '']);
        $response->assertSessionHasNoErrors();
        $this->assertNull($ticket->guest_phone);
        $this->assertSame('Printer di meja FO tidak merespons sejak pagi.', $ticket->title, 'Judul kosong diambil dari deskripsi');
    }

    public function test_phone_can_be_made_required_by_admin(): void
    {
        app(SettingService::class)->set('guest_report.phone_required', '1', 'bool');

        $this->post('/lapor/'.$this->unit('DR')->qr_token, $this->payload(['guest_phone' => '']))->assertSessionHasErrors('guest_phone');
        $this->post('/lapor/'.$this->unit('DR')->qr_token, $this->payload(['guest_phone' => 'bukan-nomor']))->assertSessionHasErrors('guest_phone');
        $this->assertSame(0, Ticket::count());
    }

    public function test_inactive_division_is_rejected(): void
    {
        $this->division()->update(['is_active' => false]);

        $this->post('/lapor/'.$this->unit('DR')->qr_token, $this->payload())->assertSessionHasErrors('guest_division_id');
    }

    public function test_up_to_two_photos_allowed_and_only_images(): void
    {
        [$response, $ticket] = $this->submit(['photos' => [UploadedFile::fake()->image('a.jpg'), UploadedFile::fake()->image('b.png')]]);
        $response->assertSessionHasNoErrors();
        $this->assertSame(2, $ticket->attachments()->count());
        $this->assertNull($ticket->attachments()->first()->user_id);

        $this->post('/lapor/'.$this->unit('DR')->qr_token, $this->payload(['photos' => [
            UploadedFile::fake()->image('a.jpg'), UploadedFile::fake()->image('b.jpg'), UploadedFile::fake()->image('c.jpg'),
        ]]))->assertSessionHasErrors('photos');

        $this->post('/lapor/'.$this->unit('DR')->qr_token, $this->payload(['photos' => [
            UploadedFile::fake()->create('dok.pdf', 10, 'application/pdf'),
        ]]))->assertSessionHasErrors('photos.0');
        $this->assertSame(1, Ticket::count());
    }

    public function test_honeypot_blocks_bots(): void
    {
        $this->post('/lapor/'.$this->unit('DR')->qr_token, $this->payload(['website' => 'http://spam']))->assertSessionHasErrors('website');
        $this->assertSame(0, Ticket::count());
    }

    public function test_reporting_is_rate_limited(): void
    {
        $url = '/lapor/'.$this->unit('DR')->qr_token;
        for ($i = 0; $i < 3; $i++) {
            $this->post($url, $this->payload())->assertRedirect();
        }
        $this->post($url, $this->payload())->assertStatus(429);
        $this->assertSame(3, Ticket::count());
    }

    public function test_invalid_qr_and_disabled_feature(): void
    {
        $this->get('/lapor/'.str_repeat('a', 48))->assertNotFound();
        $this->post('/lapor/bukan-token', $this->payload())->assertNotFound();

        app(SettingService::class)->set('guest_report.enabled', '0', 'bool');
        $token = $this->unit('DR')->qr_token;
        $this->get("/lapor/{$token}")->assertRedirect("/qr/{$token}");
        $this->post("/lapor/{$token}", $this->payload())->assertRedirect("/qr/{$token}");
        $this->assertSame(0, Ticket::count());
    }

    public function test_logged_in_user_keeps_account_flow(): void
    {
        $token = $this->unit('DR')->qr_token;
        $this->actingAs($this->makeUser(unitCode: 'DR'))->get("/lapor/{$token}")->assertRedirect("/qr/{$token}");
    }

    public function test_status_requires_ticket_number_and_correct_tracking_code(): void
    {
        [, $ticket, $code] = $this->submit();
        $this->flushSession();

        // Tanpa verifikasi: diarahkan ke form, isi tiket tidak tampil.
        $this->get("/cek-tiket/{$ticket->public_id}")->assertRedirect(route('guest.status.form', ['no' => $ticket->ticket_number]));

        $this->post('/cek-tiket', ['ticket_number' => $ticket->ticket_number, 'tracking_code' => 'SALAH123'])
            ->assertSessionHasErrors('tracking_code');
        $this->get("/cek-tiket/{$ticket->public_id}")->assertRedirect();

        // Kode boleh huruf kecil / dengan spasi.
        $this->post('/cek-tiket', ['ticket_number' => strtolower($ticket->ticket_number), 'tracking_code' => ' '.strtolower(substr($code, 0, 4)).' '.strtolower(substr($code, 4))])
            ->assertRedirect("/cek-tiket/{$ticket->public_id}");
        $this->get("/cek-tiket/{$ticket->public_id}")->assertOk()->assertSee($ticket->title)->assertSee('Menunggu petugas IT');
    }

    public function test_status_lookup_is_rate_limited(): void
    {
        [, $ticket] = $this->submit();
        for ($i = 0; $i < 10; $i++) {
            $this->post('/cek-tiket', ['ticket_number' => $ticket->ticket_number, 'tracking_code' => 'SALAH'.$i]);
        }
        $this->post('/cek-tiket', ['ticket_number' => $ticket->ticket_number, 'tracking_code' => 'SALAH'])->assertStatus(429);
    }

    public function test_account_tickets_cannot_be_opened_through_guest_status(): void
    {
        $ticket = $this->makeTicket($this->makeUser(), ['title' => 'Tiket akun rahasia'], [UploadedFile::fake()->image('x.png')]);

        $this->post('/cek-tiket', ['ticket_number' => $ticket->ticket_number, 'tracking_code' => 'ABCDEFGH'])->assertSessionHasErrors('tracking_code');
        $this->get("/cek-tiket/{$ticket->public_id}")->assertRedirect(route('guest.status.form'));
        $this->get("/cek-tiket/{$ticket->public_id}/lampiran/{$ticket->attachments()->first()->id}")->assertNotFound();
        $this->post("/cek-tiket/{$ticket->public_id}/informasi", ['message' => 'coba'])->assertNotFound();
    }

    public function test_guest_sees_public_replies_but_never_internal_notes_or_staff_names(): void
    {
        $it = $this->makeIt(['name' => 'Budi Teknisi']);
        [, $ticket] = $this->submit();
        $replies = app(TicketReplyService::class);
        $replies->add($ticket, $it, 'Kami cek ke lokasi sekarang.', ReplyVisibility::PUBLIC);
        $replies->add($ticket, $it, 'RAHASIA-INTERNAL: password router admin123', ReplyVisibility::INTERNAL,
            [UploadedFile::fake()->image('internal.png')]);
        $internalFile = TicketAttachment::where('visibility', 'INTERNAL')->firstOrFail();

        $this->get("/cek-tiket/{$ticket->public_id}")->assertOk()
            ->assertSee('Kami cek ke lokasi sekarang.')
            ->assertDontSee('RAHASIA-INTERNAL')
            ->assertDontSee('Budi Teknisi')
            ->assertDontSee('internal.png');
        $this->get("/cek-tiket/{$ticket->public_id}/lampiran/{$internalFile->id}")->assertNotFound();
    }

    public function test_guest_can_add_information_and_up_to_two_photos(): void
    {
        $it = $this->makeIt();
        [, $ticket] = $this->submit();
        $it->notifications()->delete();

        $this->post("/cek-tiket/{$ticket->public_id}/informasi", [
            'message' => 'Lampu printer berkedip oranye.',
            'photos' => [UploadedFile::fake()->image('p1.jpg'), UploadedFile::fake()->image('p2.jpg')],
        ])->assertRedirect("/cek-tiket/{$ticket->public_id}")->assertSessionHasNoErrors();

        $reply = $ticket->replies()->firstOrFail();
        $this->assertNull($reply->user_id);
        $this->assertSame(2, $reply->attachments()->count());
        $this->assertSame(1, $it->notifications()->count());
        $this->assertStringContainsString('Siti Aminah membalas', $it->notifications()->first()->data['message']);

        $photo = $reply->attachments()->first();
        $this->get("/cek-tiket/{$ticket->public_id}/lampiran/{$photo->id}?inline=1")->assertOk();
        $this->get("/cek-tiket/{$ticket->public_id}")->assertSee('Lampu printer berkedip oranye.')->assertSee('Pelapor (tanpa akun)');

        $this->post("/cek-tiket/{$ticket->public_id}/informasi", ['message' => 'Tiga foto', 'photos' => [
            UploadedFile::fake()->image('a.jpg'), UploadedFile::fake()->image('b.jpg'), UploadedFile::fake()->image('c.jpg'),
        ]])->assertSessionHasErrors('photos');

        // IT melihat balasan pelapor tamu dengan namanya.
        $this->actingAs($it)->get("/it/tiket/{$ticket->public_id}")->assertSee('Lampu printer berkedip oranye.')->assertSee('Siti Aminah');
    }

    public function test_guest_cannot_add_information_to_closed_ticket(): void
    {
        $it = $this->makeIt();
        [, $ticket] = $this->submit();
        $status = app(TicketStatusService::class);
        $status->change($ticket, TicketStatus::CLOSED, $it, 'Selesai');

        $this->get("/cek-tiket/{$ticket->public_id}")->assertSee('Tiket sudah ditutup');
        $this->post("/cek-tiket/{$ticket->public_id}/informasi", ['message' => 'Masih rusak'])->assertSessionHasErrors('message');
        $this->assertSame(0, $ticket->replies()->whereNull('user_id')->count());
    }

    public function test_status_changes_by_it_work_for_guest_ticket_without_reporter_account(): void
    {
        $it = $this->makeIt();
        [, $ticket] = $this->submit();
        $status = app(TicketStatusService::class);

        $status->change($ticket, TicketStatus::IN_PROGRESS, $it);
        $status->change($ticket->fresh(), TicketStatus::RESOLVED, $it, 'Toner diganti');

        $this->get("/cek-tiket/{$ticket->public_id}")->assertSee('sudah ditangani');
        $this->artisan('tickets:auto-close')->assertSuccessful();
    }

    public function test_forget_removes_ticket_from_this_device(): void
    {
        [, $ticket] = $this->submit();
        $this->get('/cek-tiket')->assertSee($ticket->ticket_number);

        $this->post("/cek-tiket/{$ticket->public_id}/lupakan")->assertRedirect('/cek-tiket');
        $this->get('/cek-tiket')->assertDontSee($ticket->title);
        $this->get("/cek-tiket/{$ticket->public_id}")->assertRedirect();
    }

    public function test_exports_and_reports_show_guest_reporter(): void
    {
        $it = $this->makeIt();
        [, $ticket] = $this->submit();

        $this->actingAs($it)->get('/it/tiket/export')->assertOk();
        $this->actingAs($it)->get('/it/analytics')->assertOk()->assertSee('Lapor Cepat per Divisi')->assertSee('Front Office');
        $this->actingAs($it)->get('/it/dashboard')->assertOk()->assertSee('Siti Aminah');
    }

    public function test_admin_manages_divisions_and_guest_settings(): void
    {
        $admin = $this->makeAdmin();
        $this->actingAs($admin)->get('/admin/settings')->assertOk()->assertSee('Daftar Divisi')->assertSee('Lapor Cepat');

        $this->actingAs($admin)->post('/admin/settings/divisions', ['name' => 'Spa', 'sort_order' => 5, 'is_active' => 1])->assertSessionHasNoErrors();
        $this->actingAs($admin)->post('/admin/settings/divisions', ['name' => 'Spa'])->assertSessionHasErrors('name');
        $spa = Division::where('name', 'Spa')->firstOrFail();
        $this->assertDatabaseHas('audit_logs', ['action' => 'division.created', 'entity_id' => $spa->id]);

        $this->actingAs($admin)->put("/admin/settings/divisions/{$spa->id}", ['name' => 'Spa & Wellness', 'sort_order' => 5])->assertSessionHasNoErrors();
        $this->assertFalse($spa->fresh()->is_active);

        $this->actingAs($admin)->delete("/admin/settings/divisions/{$spa->id}")->assertSessionHas('success');
        $this->assertModelMissing($spa);

        // Divisi yang sudah dipakai tiket tidak bisa dihapus.
        auth()->logout();
        $this->submit();
        $this->actingAs($admin)->delete('/admin/settings/divisions/'.$this->division()->id)->assertSessionHas('error');
        $this->assertModelExists($this->division());

        // Pengguna non-admin tidak bisa mengelola divisi.
        $this->actingAs($this->makeIt())->post('/admin/settings/divisions', ['name' => 'X'])->assertForbidden();
    }
}
