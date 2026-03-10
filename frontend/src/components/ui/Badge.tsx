import { HTMLAttributes, ReactNode } from 'react';

type BadgeVariant = 'neutral' | 'official' | 'historical' | 'internal' | 'archived' | 'success' | 'warning' | 'error';

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  children: ReactNode;
}

export function Badge({ variant = 'neutral', children, className = '', ...props }: BadgeProps) {
  const baseStyles = "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border";
  
  const variants = {
    neutral: "bg-gray-100 text-gray-800 border-gray-200",
    official: "bg-bk-yellow-light text-bk-text border-bk-yellow/30 border-l-2 border-l-bk-yellow",
    historical: "bg-amber-50 text-amber-800 border-amber-200",
    internal: "bg-gray-100 text-gray-600 border-gray-200",
    archived: "bg-gray-50 text-gray-400 border-gray-200",
    success: "bg-green-50 text-green-800 border-green-200",
    warning: "bg-yellow-50 text-yellow-800 border-yellow-200",
    error: "bg-red-50 text-red-800 border-red-200"
  };

  return (
    <span className={`${baseStyles} ${variants[variant]} ${className}`} {...props}>
      {children}
    </span>
  );
}
