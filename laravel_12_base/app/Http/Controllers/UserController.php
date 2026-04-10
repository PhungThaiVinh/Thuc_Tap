<?php

namespace App\Http\Controllers;

use App\Models\User;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http; // 👈 thêm dòng này

class UserController extends Controller
{
    public function index()
    {
        if (auth()->user()->level != 1) {
            abort(403, 'Không có quyền truy cập vào trang này.');
        }

        $users = User::all();
        return view('users.index', compact('users'));
    }

    public function create()
    {
        return view('users.create');
    }

    public function store(Request $request)
    {
        $request->validate([
            'username' => 'required|unique:users,username',
            'fullname' => 'required',
            'email' => 'required|email|unique:users,email',
            'password' => 'required|min:6',
        ]);

        User::create([
            'username' => $request->username,
            'fullname' => $request->fullname,
            'email' => $request->email,
            'password' => bcrypt($request->password),
        ]);

        return redirect()->route('users.index')->with('success', 'User created successfully!');
    }

    public function edit($id)
    {
        $user = User::findOrFail($id);
        return view('users.edit', compact('user'));
    }

    public function update(Request $request, $id)
    {
        $user = User::findOrFail($id);

        $user->username = $request->username;
        $user->fullname = $request->fullname;
        $user->email = $request->email;

        if ($user->save()) {
            return redirect()->route('users.index')->with('noti', 'User updated successfully!');
        } else {
            return back()->withErrors('Failed to update users, please try again.');
        }
    }

    public function destroy($id)
    {
        User::findOrFail($id)->delete();
        return redirect()->route('users.index')->with('success', 'User deleted successfully!!');
    }

    // =========================
    // 🚀 GỌI FASTAPI
    // =========================
    public function callFastApi()
    {
        try {
            $response = Http::get('http://127.0.0.1:8001');

            return response()->json([
                'status' => true,
                'data' => $response->json()
            ]);

        } catch (\Exception $e) {
            return response()->json([
                'status' => false,
                'message' => 'Không kết nối được API',
                'error' => $e->getMessage()
            ]);
        }
    }
}