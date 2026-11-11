import { Button } from "@/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/ui/card";
import { Chip } from "@/ui/chip";

export default function Home() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-3xl flex-col items-center justify-center gap-6 px-6">
      <h1 className="text-display font-semibold tracking-tight">@@PROJECT_NAME@@</h1>
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle>Day 0 is ready</CardTitle>
          <CardDescription>@@PROJECT_DESCRIPTION@@</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-row items-center justify-between">
          <Chip color="success" variant="soft">
            All checks green
          </Chip>
          <Button variant="primary">Start building</Button>
        </CardContent>
      </Card>
    </main>
  );
}
