import { AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";

interface ErrorBannerProps {
  title?: string;
  message: string;
  onRetry?: () => void;
}

export function ErrorBanner({
  title = "Unable to load data",
  message,
  onRetry,
}: ErrorBannerProps) {
  return (
    <div className="flex flex-col justify-between gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-red-900 sm:flex-row sm:items-center">
      <div className="flex items-start gap-2.5">
        <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-600" />
        <div>
          <p className="text-sm font-semibold">{title}</p>
          <p className="text-xs text-red-700">{message}</p>
        </div>
      </div>
      {onRetry && (
        <Button variant="outline" size="sm" onClick={onRetry} className="shrink-0 bg-white">
          Retry
        </Button>
      )}
    </div>
  );
}
