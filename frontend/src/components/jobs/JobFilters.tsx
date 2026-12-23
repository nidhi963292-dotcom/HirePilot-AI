'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';

interface JobFiltersProps {
  location: string;
  setLocation: (loc: string) => void;
  jobType: string;
  setJobType: (type: string) => void;
  onApply: () => void;
  onReset: () => void;
}

export function JobFilters({
  location,
  setLocation,
  jobType,
  setJobType,
  onApply,
  onReset,
}: JobFiltersProps) {
  return (
    <Card className="h-fit">
      <CardHeader className="pb-3">
        <CardTitle className="text-base font-bold">Filters</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4 text-sm">
        <div className="space-y-2">
          <Label htmlFor="loc-filter">Location</Label>
          <Input
            id="loc-filter"
            placeholder="e.g. Bengaluru, Remote"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
          />
        </div>

        <div className="space-y-2">
          <Label>Employment Type</Label>
          <div className="space-y-2">
            {['all', 'internship', 'full-time', 'remote'].map((t) => (
              <label key={t} className="flex items-center gap-2 cursor-pointer capitalize text-xs">
                <input
                  type="radio"
                  name="jobType"
                  value={t}
                  checked={jobType === t}
                  onChange={(e) => setJobType(e.target.value)}
                  className="rounded border-gray-300 text-primary"
                />
                {t === 'all' ? 'All Types' : t}
              </label>
            ))}
          </div>
        </div>

        <div className="pt-2 flex flex-col gap-2">
          <Button size="sm" onClick={onApply}>
            Apply Filters
          </Button>
          <Button size="sm" variant="outline" onClick={onReset}>
            Reset
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
