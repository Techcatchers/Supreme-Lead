"use client";

// HeroUI's Card with our house style: a hairline border instead of HeroUI's shadow, and calmer
// corners than its 32px. The parts come straight from HeroUI; flat names (not Card.Header) so
// Server Components can use them.
import { CardRoot, type CardProps, cn } from "@heroui/react";

type Props = Omit<CardProps, "className"> & { className?: string };

export function Card({ className, ...props }: Props) {
  return (
    <CardRoot className={cn("border-border rounded-lg border shadow-none", className)} {...props} />
  );
}

export { CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@heroui/react";
