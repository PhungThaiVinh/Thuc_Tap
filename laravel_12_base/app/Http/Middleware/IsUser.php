<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;

class IsUser
{
    public function handle(Request $request, Closure $next)
    {
        $user = Auth::user();

        if (!$user || $user->level == 1) {
            // Nếu không phải user bình thường hoặc là admin thì chặn
            //return abort(403, 'Bạn không có quyền truy cập trang này.');
            // Hoặc redirect nếu muốn
            return redirect()->route('admin.dashboard')->with('error', 'Bạn không có quyền truy cập.');
        }

        return $next($request);
    }
}
