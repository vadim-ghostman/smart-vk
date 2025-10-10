import React, { useRef, useEffect, useState } from "react";
import { cn } from "../../utils/cn";

export interface MfaCodeInputProps {
  value: string;
  onChange: (value: string) => void;
  length?: number;
  className?: string;
  disabled?: boolean;
  error?: boolean;
}

export const MfaCodeInput = React.forwardRef<HTMLDivElement, MfaCodeInputProps>(
  (
    { value, onChange, length = 6, className, disabled = false, error = false },
    ref,
  ) => {
    const inputRef = useRef<HTMLInputElement>(null);
    const [focusedIndex, setFocusedIndex] = useState<number | null>(null);

    const handlePaste = (e: React.ClipboardEvent) => {
      e.preventDefault();
      const pastedData = e.clipboardData
        .getData("text")
        .replace(/\D/g, "")
        .slice(0, length);
      onChange(pastedData);

      const nextIndex = Math.min(pastedData.length, length - 1);
      setTimeout(() => {
        if (inputRef.current) {
          inputRef.current.focus();
          inputRef.current.setSelectionRange(nextIndex, nextIndex);
        }
      }, 0);
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
      if (e.key === "Backspace") {
        if (value.length > 0) {
          const newValue = value.slice(0, -1);
          onChange(newValue);
        }
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        if (inputRef.current) {
          const newPosition = Math.max(0, inputRef.current.selectionStart! - 1);
          inputRef.current.setSelectionRange(newPosition, newPosition);
        }
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        if (inputRef.current) {
          const newPosition = Math.min(
            value.length,
            inputRef.current.selectionStart! + 1,
          );
          inputRef.current.setSelectionRange(newPosition, newPosition);
        }
      } else if (e.key === "Delete") {
        if (value.length > 0) {
          const newValue = value.slice(0, -1);
          onChange(newValue);
        }
      }
    };

    const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      const inputValue = e.target.value.replace(/\D/g, "").slice(0, length);
      onChange(inputValue);
    };

    const handleFocus = () => {
      setFocusedIndex(0);
    };

    const handleBlur = () => {
      setFocusedIndex(null);
    };

    const handleContainerClick = () => {
      if (inputRef.current && !disabled) {
        inputRef.current.focus();
      }
    };

    useEffect(() => {
      if (inputRef.current && !disabled) {
        inputRef.current.focus();
      }
    }, [disabled]);

    return (
      <div
        ref={ref}
        className={cn("relative flex gap-2 justify-center", className)}
        onClick={handleContainerClick}
      >
        <input
          ref={inputRef}
          type="text"
          inputMode="numeric"
          pattern="[0-9]*"
          value={value}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          onPaste={handlePaste}
          onFocus={handleFocus}
          onBlur={handleBlur}
          disabled={disabled}
          className="absolute opacity-0 pointer-events-none"
          autoComplete="one-time-code"
        />

        {Array.from({ length }, (_, index) => {
          const digit = value[index] || "";
          const isFocused =
            focusedIndex !== null &&
            index === Math.min(value.length, length - 1);

          return (
            <div
              key={index}
              className={cn(
                "w-12 h-14 flex items-center justify-center",
                "border-2 rounded-xl transition-all duration-200",
                "text-2xl font-semibold",
                "bg-white/80 backdrop-blur-sm",
                "border-teal-200/50",
                "focus-within:border-teal-500 focus-within:ring-2 focus-within:ring-teal-500/20",
                error && "border-red-400 ring-2 ring-red-400/20",
                isFocused && "border-teal-500 ring-2 ring-teal-500/20",
                disabled && "opacity-50 cursor-not-allowed",
                !disabled && "cursor-pointer hover:border-teal-300",
              )}
            >
              <span
                className={cn(
                  "select-none",
                  digit ? "text-gray-800" : "text-gray-400",
                )}
              >
                {digit}
              </span>
            </div>
          );
        })}
      </div>
    );
  },
);

MfaCodeInput.displayName = "MfaCodeInput";
