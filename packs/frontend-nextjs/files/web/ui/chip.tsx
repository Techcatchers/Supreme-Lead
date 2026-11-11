"use client";

// HeroUI's Chip with our house style: squarer than HeroUI's pill, a faint inset ring for definition,
// and tabular figures so timestamps and counts line up.
import { Chip as HeroChip, type ChipProps, cn } from "@heroui/react";

type Props = Omit<ChipProps, "className"> & { className?: string };

export function Chip({ className, ...props }: Props) {
  return (
    <HeroChip
      className={cn("rounded-md tabular-nums ring-1 ring-current/15 ring-inset", className)}
      {...props}
    />
  );
}
