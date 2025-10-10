import React from "react";
import { Loader2 } from "lucide-react";

interface LoadingSpinnerProps {
  message?: string;
  size?: number;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  message = "Načítavam...",
  size = 40,
}) => {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen p-6">
      <Loader2
        className="animate-spin text-blue-600"
        style={{ width: size, height: size }}
      />
      {message && <p className="mt-4 text-gray-600 text-center">{message}</p>}
    </div>
  );
};
