"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useLogin } from "../../hooks/useLogin";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { MfaCodeInput } from "../../components/ui/MfaCodeInput";
import { getDashboardRoute } from "../../utils/routeUtils";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [mfaCode, setMfaCode] = useState("");
  const [showMfaInput, setShowMfaInput] = useState(false);
  const [savedCredentials, setSavedCredentials] = useState<{
    email: string;
    password: string;
  } | null>(null);
  const { login, isLoading, error } = useLogin();
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (showMfaInput && savedCredentials) {
      const result = await login(
        savedCredentials.email,
        savedCredentials.password,
        mfaCode,
      );
      if (result.success && result.user) {
        const dashboardRoute = getDashboardRoute(
          result.user.roles.map((role) => role.name),
        );
        router.push(dashboardRoute);
      } else {
        setShowMfaInput(false);
        setSavedCredentials(null);
        setMfaCode("");
      }
    } else {
      const result = await login(email, password);
      if (result.success && result.user) {
        const dashboardRoute = getDashboardRoute(
          result.user.roles.map((role) => role.name),
        );
        router.push(dashboardRoute);
      } else if (result.requiresMfa) {
        setShowMfaInput(true);
        setSavedCredentials({ email, password });
      }
    }
  };

  return (
    <div className="min-h-screen relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-br from-slate-50 via-white to-gray-100">
        <div className="absolute inset-0 bg-gradient-to-tr from-teal-100/30 via-transparent to-cyan-100/20"></div>
        <div className="absolute inset-0 bg-gradient-to-bl from-transparent via-teal-50/20 to-transparent"></div>
      </div>

      <div className="absolute top-20 left-10 w-32 h-32 bg-teal-200/20 rounded-full blur-xl animate-pulse"></div>
      <div className="absolute top-40 right-20 w-24 h-24 bg-cyan-300/20 rounded-full blur-lg animate-pulse delay-1000"></div>
      <div className="absolute bottom-20 left-1/4 w-40 h-40 bg-teal-100/15 rounded-full blur-2xl animate-pulse delay-2000"></div>
      <div className="absolute bottom-40 right-1/3 w-28 h-28 bg-cyan-200/20 rounded-full blur-xl animate-pulse delay-500"></div>

      <div className="relative z-10 min-h-screen flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
        <div className="w-full max-w-md">
          <div className="backdrop-blur-xl bg-white/80 border border-teal-200/30 rounded-3xl shadow-2xl p-8 space-y-8">
            <div className="text-center space-y-2">
              <div className="mx-auto w-16 h-16 bg-gradient-to-br from-teal-500 to-cyan-500 rounded-2xl flex items-center justify-center mb-4 shadow-lg">
                <svg
                  className="w-8 h-8 text-white"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"
                  />
                </svg>
              </div>
              <h2 className="text-3xl font-bold text-gray-800">Výberko</h2>
              <p className="text-gray-600 text-sm">
                {showMfaInput ? "Zadajte MFA kód" : "Prihláste sa do systému"}
              </p>
            </div>

            <form className="space-y-6" onSubmit={handleSubmit}>
              {!showMfaInput ? (
                <div className="space-y-4">
                  <div>
                    <Input
                      id="email"
                      name="email"
                      type="email"
                      autoComplete="email"
                      required
                      className="w-full px-4 py-3 bg-white/60 border border-teal-200/50 rounded-xl text-gray-800 placeholder-gray-500 focus:bg-white/80 focus:border-teal-500 focus:ring-2 focus:ring-teal-500/20 transition-all duration-200"
                      placeholder="Email adresa"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                    />
                  </div>
                  <div>
                    <Input
                      id="password"
                      name="password"
                      type="password"
                      autoComplete="current-password"
                      required
                      className="w-full px-4 py-3 bg-white/60 border border-teal-200/50 rounded-xl text-gray-800 placeholder-gray-500 focus:bg-white/80 focus:border-teal-500 focus:ring-2 focus:ring-teal-500/20 transition-all duration-200"
                      placeholder="Heslo"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                    />
                  </div>
                </div>
              ) : (
                <div className="space-y-6">
                  <div className="text-center">
                    <p className="text-gray-700 text-sm mb-2">
                      Pre účet{" "}
                      <span className="font-semibold text-gray-800">
                        {savedCredentials?.email}
                      </span>
                    </p>
                    <p className="text-gray-500 text-xs">
                      Zadajte 6-miestny kód z vašej autentifikačnej aplikácie
                    </p>
                  </div>

                  <div className="flex justify-center">
                    <MfaCodeInput
                      value={mfaCode}
                      onChange={setMfaCode}
                      disabled={isLoading}
                      error={!!error}
                    />
                  </div>

                  <div className="text-center">
                    <button
                      type="button"
                      onClick={() => {
                        setShowMfaInput(false);
                        setSavedCredentials(null);
                        setMfaCode("");
                      }}
                      className="text-sm text-teal-600 hover:text-teal-700 transition-colors duration-200 underline"
                    >
                      Späť na prihlásenie
                    </button>
                  </div>
                </div>
              )}

              {error && (
                <div className="bg-red-50 border border-red-200 rounded-xl p-3">
                  <div className="flex items-center space-x-2">
                    <svg
                      className="w-5 h-5 text-red-500 flex-shrink-0"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                      />
                    </svg>
                    <p className="text-red-700 text-sm">{error}</p>
                  </div>
                </div>
              )}

              <div>
                <Button
                  type="submit"
                  disabled={isLoading}
                  className="w-full py-3 px-6 bg-gradient-to-r from-teal-500 to-cyan-500 hover:from-teal-600 hover:to-cyan-600 text-white font-semibold rounded-xl transition-all duration-200 hover:scale-[1.02] active:scale-[0.98] disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 shadow-lg hover:shadow-xl"
                >
                  {isLoading ? (
                    <div className="flex items-center justify-center space-x-2">
                      <svg
                        className="animate-spin w-5 h-5"
                        fill="none"
                        viewBox="0 0 24 24"
                      >
                        <circle
                          className="opacity-25"
                          cx="12"
                          cy="12"
                          r="10"
                          stroke="currentColor"
                          strokeWidth="4"
                        ></circle>
                        <path
                          className="opacity-75"
                          fill="currentColor"
                          d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                        ></path>
                      </svg>
                      <span>
                        {showMfaInput
                          ? "Overuje MFA kód..."
                          : "Prihlasuje sa..."}
                      </span>
                    </div>
                  ) : showMfaInput ? (
                    "Overiť MFA kód"
                  ) : (
                    "Prihlásiť sa"
                  )}
                </Button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
