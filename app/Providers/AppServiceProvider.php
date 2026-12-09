<?php

namespace App\Providers;

use App\Models\User;
use App\Services\Ai\AiManager;
use App\Services\Ai\AiProvider;
use Illuminate\Cache\RateLimiting\Limit;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Http\Request;
use Illuminate\Pagination\Paginator;
use Illuminate\Support\Carbon;
use Illuminate\Support\Facades\Blade;
use Illuminate\Support\Facades\Gate;
use Illuminate\Support\Facades\RateLimiter;
use Illuminate\Support\Facades\URL;
use Illuminate\Support\ServiceProvider;

class AppServiceProvider extends ServiceProvider
{
    public function register(): void
    {
        // Provider AI dibuat dari konfigurasi; test mengganti binding ini dengan FakeAiProvider.
        $this->app->bind(AiProvider::class, fn ($app) => $app->make(AiManager::class)->makeProvider());
    }

    public function boot(): void
    {
        Carbon::setLocale(config('app.locale'));
        Paginator::useTailwind();
        Blade::anonymousComponentPath(resource_path('views/layouts'), 'layouts');

        // Deteksi lazy loading (N+1) saat development/test.
        Model::preventLazyLoading(! $this->app->isProduction());

        // Paksa HTTPS hanya bila APP_URL memakai https — instalasi awal sebelum SSL aktif tetap dapat dipakai.
        if ($this->app->isProduction() && str_starts_with((string) config('app.url'), 'https://')) {
            URL::forceScheme('https');
        }

        Gate::define('access-it', fn (User $user) => $user->isItStaff());
        Gate::define('access-admin', fn (User $user) => $user->isItAdmin());

        // Lapisan kedua rate limit login (per IP), selain limit per akun di LoginRequest.
        RateLimiter::for('login', fn (Request $request) => Limit::perMinute(20)->by($request->ip()));
        // Anti-spam pembuatan tiket.
        RateLimiter::for('tickets', fn (Request $request) => Limit::perMinute(10)->by($request->user()?->id ?: $request->ip()));

        // Lapor Cepat (tanpa login). Staf satu hotel umumnya berbagi satu IP publik (Wi-Fi/NAT),
        // jadi batas per IP dibuat longgar dan ditambah batas per unit untuk meredam spam.
        RateLimiter::for('guest-report', fn (Request $request) => [
            Limit::perMinute(3)->by('gr-ip-min:'.$request->ip()),
            Limit::perHour(20)->by('gr-ip:'.$request->ip()),
            Limit::perHour(40)->by('gr-unit:'.$request->route('token')),
        ]);
        // Cek status: meredam tebak-tebakan kode pelacakan.
        RateLimiter::for('guest-lookup', fn (Request $request) => [
            Limit::perMinute(10)->by('gl-ip:'.$request->ip()),
            Limit::perHour(20)->by('gl-no:'.strtoupper((string) $request->input('ticket_number'))),
        ]);
        RateLimiter::for('guest-reply', fn (Request $request) => [
            Limit::perMinute(3)->by('gp-ip:'.$request->ip()),
            // Middleware throttle berjalan sebelum route model binding: parameter masih berupa public_id.
            Limit::perHour(15)->by('gp-t:'.(is_object($request->route('ticket')) ? $request->route('ticket')->public_id : (string) $request->route('ticket'))),
        ]);
    }
}
