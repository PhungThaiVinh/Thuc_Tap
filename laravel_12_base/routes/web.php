<?php

use Illuminate\Support\Facades\Route;
use Illuminate\Support\Facades\File;

// Controllers
use App\Http\Controllers\AuthController;
use App\Http\Controllers\RegisterController;
use App\Http\Controllers\UserController;
use App\Http\Controllers\UserGoogleMapsController;
use App\Http\Controllers\LocationController;
use App\Http\Controllers\FileUploadController;
use App\Http\Controllers\UserReviewController;
use App\Http\Controllers\NguoidungController;
use App\Http\Controllers\SettingController;
use App\Http\Controllers\PlaceController;
use App\Http\Controllers\DataExportController;

// =============================
// AUTH
// =============================

// Login
Route::get('/', function () {
    return view('auth.login');
})->name('login');

Route::post('/login', [AuthController::class, 'login'])->name('login.post');

// Logout
Route::post('/logout', [AuthController::class, 'logout'])->name('logout');

// Register
Route::get('/register', [RegisterController::class, 'showRegisterForm'])->name('register');
Route::post('/register', [RegisterController::class, 'register'])->name('register.post');


// =============================
// ADMIN DASHBOARD
// =============================
Route::get('/dashboard', function () {
    if (auth()->user()->level != 1) {
        abort(403, 'Không có quyền truy cập vào trang này.');
    }

    $userCount = \App\Models\User::query()->count();
    $locationCount = \App\Models\Location::query()->count();
    $usersreviewCount = \App\Models\UserReview::query()->count();
    $locationCount = \App\Models\Location::count();
    $usersreviewCount = \App\Models\UserReview::count();
    $locationsReviews = \App\Models\Location::withCount('userReviews')->get();

    return view('dashboard', compact('userCount','locationCount','usersreviewCount','locationsReviews'));

})->middleware('auth')->name('admin.dashboard');


// =============================
// ROUTE CẦN LOGIN
// =============================
Route::middleware(['auth'])->group(function () {

    // ================= USER =================
    Route::resource('users', UserController::class);

    // 🚀 TEST FASTAPI
    Route::get('/call-api', [UserController::class, 'callFastApi']);

    // ================= REVIEW =================
    Route::get('/users-reviews', [UserReviewController::class, 'index'])->name('usersreviews.index');

    // ================= GOOGLE MAP =================
    Route::get('/google', [UserGoogleMapsController::class, 'index']);

    // ================= LOCATION =================
    Route::get('/locations', [LocationController::class, 'index'])->name('locations.index');

    // ================= FILE =================
    Route::get('/upload', [FileUploadController::class, 'index'])->name('upload.index');
    Route::get('/download/{location_id}', [FileUploadController::class, 'download']);
    Route::get('/review', [FileUploadController::class, 'index']);

    // ================= SETTINGS =================
    Route::get('/settings', [SettingController::class, 'index'])->name('settings.index');
    Route::post('/settings', [SettingController::class, 'update'])->name('settings.update');

    // ================= SEARCH =================
    Route::get('/places/search', [PlaceController::class, 'search']);

    // ================= EXPORT =================
    Route::get('/download-all-data', [DataExportController::class, 'download']);

    // ================= NGƯỜI DÙNG =================
    Route::get('/nguoidung/dashboard', [NguoidungController::class, 'showChart1'])->name('nguoidung.dashboard');
    Route::get('/nguoidung/show/{location_id}', [NguoidungController::class, 'showChart1'])->name('nguoidung.showChart1');
    Route::get('/nguoidung/chart/{id}', [NguoidungController::class, 'chart'])->name('nguoidung.chart');
    Route::get('/nguoidung/sosanh', [NguoidungController::class, 'showSoSanh'])->name('nguoidung.sosanh');
    Route::get('/sosanh/{id1}/{id2}', [NguoidungController::class, 'soSanhPlace'])->name('sosanh.place');
    Route::get('/nguoidung/chart-sosanh/{id}', [NguoidungController::class, 'chartSoSanh'])->name('nguoidung.chart_sosanh');

    // Update user
    Route::put('/user/update/{id}', [NguoidungController::class, 'update'])->name('user.update');

    // History
    Route::post('/save-history', [NguoidungController::class, 'saveHistory'])->name('user.saveHistory');
    Route::post('/nguoidung/clear-history', [NguoidungController::class, 'clearHistory'])->name('nguoidung.clearHistory');
});