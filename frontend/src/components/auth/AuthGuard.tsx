
"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";

interface AuthGuardProps {
  children: React.ReactNode;
}

export default function AuthGuard({
  children,
}: AuthGuardProps) {
  const router = useRouter();

  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;

    const checkAuthentication = async () => {
      try {
        // 1. Cek apakah token tersedia
        const token =
          sessionStorage.getItem("access_token") ||
          localStorage.getItem("access_token");

        if (!token) {
          router.replace("/signin");
          return;
        }

        // 2. Minta backend memvalidasi JWT
        // Endpoint ini harus merupakan endpoint yang dilindungi JWT.
        await api.get("/users/profile");

        // 3. Jika berhasil, user terautentikasi
        if (isMounted) {
          setIsAuthenticated(true);
        }

      } catch (error) {
        console.error("Authentication failed:", error);

        // Jika gagal, kembali ke halaman login
        if (isMounted) {
          sessionStorage.removeItem("access_token");
          localStorage.removeItem("access_token");
          router.replace("/signin");
        }

      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    checkAuthentication();

    return () => {
      isMounted = false;
    };
  }, [router]);

  // 4. Tampilkan loading selama validasi
  if (isLoading || !isAuthenticated) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-sm text-gray-500">
          Checking authentication...
        </p>
      </div>
    );
  }

  // 5. Jika valid, tampilkan Dashboard
  return <>{children}</>;
}
