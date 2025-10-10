"use client";

import Link from "next/link";

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <h1 className="text-4xl font-bold text-gray-900 mb-8">Smart VK System</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Admin</h2>
          <Link
            href="/admin/dashboard"
            className="block text-blue-600 hover:underline"
          >
            Admin Dashboard
          </Link>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Gestor</h2>
          <Link
            href="/gestor/dashboard"
            className="block text-blue-600 hover:underline"
          >
            Gestor Dashboard
          </Link>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Komisia</h2>
          <Link
            href="/komisia/dashboard"
            className="block text-blue-600 hover:underline"
          >
            Komisia Dashboard
          </Link>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Uchadzac</h2>
          <Link
            href="/uchadzac/dashboard"
            className="block text-blue-600 hover:underline"
          >
            Uchadzac Dashboard
          </Link>
        </div>
      </div>
    </div>
  );
}
