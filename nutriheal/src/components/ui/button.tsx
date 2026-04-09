type Props = {
  children: any;
  variant?: "hero" | "outline" | "default";
  size?: "lg" | "sm";
  className?: string;
};

export function Button({
  children,
  variant = "default",
  size = "lg",
  className = "",
}: Props) {
  let base =
    "rounded-xl font-semibold transition flex items-center justify-center";

  let sizes = size === "lg" ? "px-6 py-3 text-base" : "px-4 py-2 text-sm";

  let variants = {
    hero:
      "bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-lg hover:scale-105",
    outline:
      "border border-gray-500 text-white hover:bg-white/10",
    default:
      "bg-blue-600 text-white hover:bg-blue-700",
  };

  return (
    <button className={`${base} ${sizes} ${variants[variant]} ${className}`}>
      {children}
    </button>
  );
}