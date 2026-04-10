<?php
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

// Đảm bảo route này khớp với URL bạn gọi từ fetch
Route::get('/places/search', function (Request $request) {
    $query = $request->query('query');
    
    // Ở đây bạn sẽ viết logic lấy dữ liệu từ DB hoặc Google Maps
    // Tạm thời trả về dữ liệu mẫu để kiểm tra kết nối
    return response()->json([
        ['name' => 'Lotte Mart Cần Thơ'],
        ['name' => 'Sense City Cần Thơ'],
        ['name' => 'Đại học Cần Thơ']
    ]);
});