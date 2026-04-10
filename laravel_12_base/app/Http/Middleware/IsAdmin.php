<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;

class IsAdmin
{
    public function handle(Request $request, Closure $next)
    {
        if (!Auth::check() || Auth::user()->level != 1) {
            abort(403, 'Không có quyền truy cập.');
            // Hoặc redirect về trang khác:
            // return redirect()->route('login');
        }
        return $next($request);
    }
}
