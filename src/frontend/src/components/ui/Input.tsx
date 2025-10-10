import React from "react";
import { cn } from "../../utils/cn";

export interface InputProps
  extends Omit<React.InputHTMLAttributes<HTMLInputElement>, "size"> {
  label?: string;
  error?: string;
  helperText?: string;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  size?: "sm" | "md" | "lg";
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  (
    {
      className,
      type = "text",
      label,
      error,
      helperText,
      leftIcon,
      rightIcon,
      size = "md",
      id,
      ...props
    },
    ref,
  ) => {
    const inputId = id || `input-${Math.random().toString(36).substr(2, 9)}`;

    const baseStyles = [
      "block w-full rounded-lg border-0 py-1.5 text-gray-900",
      "ring-1 ring-inset ring-gray-300 placeholder:text-gray-400",
      "focus:ring-2 focus:ring-inset focus:ring-blue-600",
      "disabled:cursor-not-allowed disabled:bg-gray-50 disabled:text-gray-500",
      "transition-colors duration-200",
    ];

    const sizes = {
      sm: "px-3 py-1.5 text-sm",
      md: "px-3 py-2 text-base",
      lg: "px-4 py-3 text-lg",
    };

    const errorStyles = error
      ? [
          "ring-red-300 focus:ring-red-600",
          "text-red-900 placeholder:text-red-300",
        ]
      : [];

    const iconStyles =
      leftIcon || rightIcon
        ? [leftIcon ? "pl-10" : "pl-3", rightIcon ? "pr-10" : "pr-3"]
        : [];

    return (
      <div className="w-full">
        {label && (
          <label
            htmlFor={inputId}
            className="block text-sm font-medium text-gray-700 mb-1"
          >
            {label}
          </label>
        )}

        <div className="relative">
          {leftIcon && (
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <span className="text-gray-400 text-sm">{leftIcon}</span>
            </div>
          )}

          <input
            ref={ref}
            type={type}
            id={inputId}
            className={cn(
              baseStyles,
              sizes[size],
              errorStyles,
              iconStyles,
              className,
            )}
            {...props}
          />

          {rightIcon && (
            <div className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
              <span className="text-gray-400 text-sm">{rightIcon}</span>
            </div>
          )}
        </div>

        {error && (
          <p className="mt-1 text-sm text-red-600" role="alert">
            {error}
          </p>
        )}

        {helperText && !error && (
          <p className="mt-1 text-sm text-gray-500">{helperText}</p>
        )}
      </div>
    );
  },
);

Input.displayName = "Input";
