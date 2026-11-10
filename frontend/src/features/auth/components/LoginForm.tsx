
"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import { loginSchema, type LoginFormData } from "../schema";

export default function LoginForm() {
  const router = useRouter();

  const [showPassword, setShowPassword] = useState(false);
  const [message, setMessage] = useState("");

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
      keepLoggedIn: false,
    },
    mode: "onTouched",
  });

  const handleLogin = async (data: LoginFormData) => {
    setMessage("");

    try {
      // 1. Kirim email dan password ke backend
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/auth/login`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            email: data.email,
            password: data.password,
          }),
        }
      );

      // 2. Ambil response dari backend
      const result = await response.json();

      // 3. Jika login gagal
      if (!response.ok) {
        const errorMessage =
          typeof result.detail === "string"
            ? result.detail
            : result.detail?.message || "Login gagal";

        throw new Error(errorMessage);
      }

      // 4. Pastikan token tersedia
      if (!result.access_token) {
        throw new Error("Token tidak ditemukan dari backend");
      }

      // 5. Simpan token berdasarkan pilihan Keep me logged in
      sessionStorage.removeItem("access_token");
      localStorage.removeItem("access_token");

      if (data.keepLoggedIn) {
        localStorage.setItem("access_token", result.access_token);
      } else {
        sessionStorage.setItem("access_token", result.access_token);
      }

      // 6. Redirect ke Dashboard
      router.push("/dashboard");

    } catch (error) {
      if (error instanceof Error) {
        setMessage(error.message);
      } else {
        setMessage("Terjadi kesalahan saat login");
      }
    }
  };

  return (
    <form onSubmit={handleSubmit(handleLogin)} className="space-y-5">
      <div>
        <label className="mb-2 block text-sm font-medium text-gray-700">
          Email Address
        </label>

        <input
          {...register("email")}
          type="email"
          placeholder="name@example.com"
          className="h-12 w-full rounded-lg border border-gray-300 bg-white px-4 text-sm text-gray-800 outline-none focus:border-blue-500"
        />

        {errors.email && (
          <p className="mt-1 text-xs text-red-500">
            {errors.email.message}
          </p>
        )}
      </div>

      <div>
        <label className="mb-2 block text-sm font-medium text-gray-700">
          Password
        </label>

        <div className="relative">
          <input
            {...register("password")}
            type={showPassword ? "text" : "password"}
            placeholder="Enter your password"
            className="h-12 w-full rounded-lg border border-gray-300 bg-white px-4 pr-20 text-sm text-gray-800 outline-none focus:border-blue-500"
          />

          <button
            type="button"
            onClick={() => setShowPassword(!showPassword)}
            className="absolute right-4 top-1/2 -translate-y-1/2 text-xs text-gray-500"
          >
            {showPassword ? "Hide" : "Show"}
          </button>
        </div>

        {errors.password && (
          <p className="mt-1 text-xs text-red-500">
            {errors.password.message}
          </p>
        )}
      </div>

      <label className="flex items-center gap-2 text-sm text-gray-600">
        <input
          {...register("keepLoggedIn")}
          type="checkbox"
          className="h-4 w-4 accent-blue-600"
        />
        Keep me logged in
      </label>

      <button
        type="submit"
        disabled={isSubmitting}
        className="flex h-12 w-full items-center justify-center rounded-lg bg-blue-600 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-60"
      >
        {isSubmitting ? "Signing In..." : "Sign In"}
      </button>

      {message && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-600">
          {message}
        </div>
      )}
    </form>
  );
}
