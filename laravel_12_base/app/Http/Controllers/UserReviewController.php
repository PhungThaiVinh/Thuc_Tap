<?php
namespace App\Http\Controllers;

use App\Models\Location;
use App\Models\UserReview;
use Illuminate\Http\Request;

class UserReviewController extends Controller
{
    public function index()
    {
        if (auth()->user()->level != 1) {
            abort(403, 'Không có quyền truy cập vào trang này.');
        }
        $usersreview = UserReview::with('location')->get(); // Lấy tất cả các location từ cơ sở dữ liệu
        return view('usersreview.index', compact('usersreview'));  // Truyền vào view
    }
    
}
