<?php

namespace App\Enums;

enum TicketSource: string
{
    case WEB = 'WEB';
    case QR = 'QR';
    case GUEST = 'GUEST';

    public function label(): string
    {
        return match ($this) {
            self::WEB => 'Web',
            self::QR => 'QR Code',
            self::GUEST => 'Lapor Cepat (tanpa akun)',
        };
    }
}
