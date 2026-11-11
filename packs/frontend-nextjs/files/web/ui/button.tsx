"use client";

// HeroUI's Button with our house style on top: HeroUI renders its own classes, and these utilities
// override them. Squarer corners than HeroUI's pill, and a crisp top highlight on solid variants.
// Brand it further here, never at call sites.
import { Button as HeroButton, type ButtonProps, tv } from "@heroui/react";

const house = tv({
  base: "rounded-lg tracking-tight",
  variants: {
    variant: {
      primary: "shadow-[inset_0_1px_0_rgb(255_255_255/0.18)]",
      secondary: "",
      tertiary: "",
      outline: "",
      ghost: "",
      danger: "shadow-[inset_0_1px_0_rgb(255_255_255/0.18)]",
      "danger-soft": "",
    },
  },
});

type Props = Omit<ButtonProps, "className"> & { className?: string };

export function Button({ className, variant, ...props }: Props) {
  return <HeroButton variant={variant} className={house({ variant, className })} {...props} />;
}
