import { ButtonHTMLAttributes, ReactNode } from 'react';

type Variant = 'primary' | 'secondary' | 'tertiary' | 'outline';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  children: ReactNode;
}

export function Button({ variant = 'primary', children, className = '', ...props }: ButtonProps) {
  const baseStyles = "inline-flex items-center justify-center rounded-full font-medium transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-bk-yellow focus:ring-offset-2 active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none";
  
  const variants = {
    primary: "bg-gradient-to-r from-bk-yellow to-bk-yellow-hover text-white hover:opacity-90 px-5 py-2.5 text-sm shadow-sm",
    secondary: "bg-white text-bk-text border border-bk-border hover:bg-gray-50 px-5 py-2.5 text-sm",
    outline: "bg-white text-bk-yellow border border-bk-yellow hover:bg-bk-yellow-light px-5 py-2.5 text-sm uppercase tracking-wider font-semibold",
    tertiary: "text-bk-text-muted hover:text-bk-text px-2 py-1.5 text-sm underline-offset-4 hover:underline"
  };

  return (
    <button className={`${baseStyles} ${variants[variant]} ${className}`} {...props}>
      {children}
    </button>
  );
}
