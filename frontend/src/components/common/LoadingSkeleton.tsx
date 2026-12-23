import { Skeleton } from "@/components/ui/skeleton";

export default function LoadingSkeleton({ className = "h-24 w-full" }: { className?: string }) {
  return <Skeleton className={className} />;
}
