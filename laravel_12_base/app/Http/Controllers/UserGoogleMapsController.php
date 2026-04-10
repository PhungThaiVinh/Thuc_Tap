<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;

class UserGoogleMapsController extends Controller
{
    public function index()
    {
        if (auth()->user()->level != 1) {
            abort(403, 'Không có quyền truy cập vào trang này.');
        }
        return view('usergooglemaps.index');  // Đảm bảo view được trả về chính xác
    }
}
