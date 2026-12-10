import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Camera, Compass, Save, Send } from "lucide-react";
import { useGeolocation } from "../../hooks/useGeolocation";
import { useOnlineStatus } from "../../hooks/useOnlineStatus";
import { useAuthStore } from "../../store/useAuthStore";
import { IssueCategory } from "../../types";
import { CATEGORY_LABELS } from "../../utils/formatters";
import { IssueMap } from "../maps/IssueMap";

const reportSchema = z.object({
  category: z.enum([
    "road_infrastructure",
    "waste_sanitation",
    "water",
    "public_utilities",
    "environment",
    "other",
  ]),
  title: z.string().min(4, "Please enter a clear short title (min 4 characters)").max(200),
  description: z
    .string()
    .min(10, "Describe the issue clearly (English, Tamil, or Hindi supported)")
    .max(4000),
  latitude: z.number().min(-90).max(90),
  longitude: z.number().min(-180).max(180),
  address: z.string().max(300).optional(),
  consent_granted: z.literal(true, {
    errorMap: () => ({ message: "Please confirm consent for civic processing and evidence review." }),
  }),
});

export type ReportFormValues = z.infer<typeof reportSchema>;

interface ReportFormProps {
  onSubmitOnline: (values: ReportFormValues, photo: File | null) => Promise<void>;
  isSubmitting: boolean;
}

export const ReportForm: React.FC<ReportFormProps> = ({ onSubmitOnline, isSubmitting }) => {
  const isOnline = useOnlineStatus();
  const addOfflineDraft = useAuthStore((s) => s.addOfflineDraft);
  const { captureLocation, loading: geoLoading, error: geoError } = useGeolocation();
  const [photo, setPhoto] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [draftSavedMsg, setDraftSavedMsg] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    reset,
    formState: { errors },
  } = useForm<ReportFormValues>({
    resolver: zodResolver(reportSchema),
    defaultValues: {
      category: "road_infrastructure",
      title: "",
      description: "",
      latitude: 13.0827,
      longitude: 80.2707,
      address: "",
      consent_granted: true,
    },
  });

  const lat = watch("latitude");
  const lng = watch("longitude");

  const handleUseGPS = async () => {
    const coords = await captureLocation();
    if (coords) {
      setValue("latitude", coords.lat, { shouldValidate: true });
      setValue("longitude", coords.lng, { shouldValidate: true });
    }
  };

  const handlePhotoChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0] || null;
    setPhoto(f);
    if (f) {
      setPreviewUrl(URL.createObjectURL(f));
    } else {
      setPreviewUrl(null);
    }
  };

  const onFormSubmit = async (values: ReportFormValues) => {
    if (!isOnline) {
      addOfflineDraft({
        id: `draft-${Date.now()}`,
        category: values.category,
        title: values.title,
        description: values.description,
        latitude: values.latitude,
        longitude: values.longitude,
        address: values.address,
        savedAt: new Date().toISOString(),
      });
      setDraftSavedMsg("Saved offline! You can submit it once internet connectivity returns.");
      reset();
      return;
    }
    await onSubmitOnline(values, photo);
  };

  return (
    <form onSubmit={handleSubmit(onFormSubmit)} className="space-y-5">
      {draftSavedMsg && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-sm text-emerald-800">
          {draftSavedMsg}
        </div>
      )}

      <div>
        <label className="block text-sm font-medium text-slate-800 mb-1">Issue Category</label>
        <select
          {...register("category")}
          className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-civic-600"
        >
          {(Object.keys(CATEGORY_LABELS) as IssueCategory[]).map((cat) => (
            <option key={cat} value={cat}>
              {CATEGORY_LABELS[cat]}
            </option>
          ))}
        </select>
        {errors.category && <p className="text-xs text-rose-600 mt-1">{errors.category.message}</p>}
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-800 mb-1">Title</label>
        <input
          type="text"
          placeholder="e.g., Large pothole near bus stop / சாலை குழி"
          {...register("title")}
          className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-civic-600"
        />
        {errors.title && <p className="text-xs text-rose-600 mt-1">{errors.title.message}</p>}
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-800 mb-1">
          Description (English, Tamil, or Hindi)
        </label>
        <textarea
          rows={4}
          placeholder="Provide landmark details, severity, and safety impact..."
          {...register("description")}
          className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-civic-600"
        />
        {errors.description && (
          <p className="text-xs text-rose-600 mt-1">{errors.description.message}</p>
        )}
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-800 mb-1">
          Photographic Evidence (JPEG, PNG, WEBP — EXIF metadata automatically stripped)
        </label>
        <label className="flex items-center justify-center gap-2 border-2 border-dashed border-slate-300 rounded-xl p-4 cursor-pointer hover:border-civic-600 bg-slate-50">
          <Camera className="w-5 h-5 text-civic-600" />
          <span className="text-sm font-medium text-slate-700">
            {photo ? photo.name : "Capture or choose issue photo"}
          </span>
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={handlePhotoChange}
            className="hidden"
          />
        </label>
        {previewUrl && (
          <img
            src={previewUrl}
            alt="Selected evidence preview"
            className="mt-3 h-40 w-full object-cover rounded-lg border border-slate-200"
          />
        )}
      </div>

      <div className="space-y-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <label className="text-sm font-medium text-slate-800">
            Location (Use GPS or click map to adjust pin)
          </label>
          <button
            type="button"
            onClick={handleUseGPS}
            disabled={geoLoading}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-civic-50 text-civic-700 border border-civic-200 hover:bg-civic-100"
          >
            <Compass className="w-4 h-4" />
            {geoLoading ? "Locating..." : "Use Current GPS"}
          </button>
        </div>

        {geoError && <p className="text-xs text-amber-700">{geoError}</p>}

        <IssueMap
          center={[lat, lng]}
          zoom={14}
          selectedPoint={[lat, lng]}
          onSelectPoint={(newLat, newLng) => {
            setValue("latitude", newLat, { shouldValidate: true });
            setValue("longitude", newLng, { shouldValidate: true });
          }}
          heightClass="h-64"
        />

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
          <div>
            <label className="block text-xs text-slate-500">Latitude</label>
            <input
              type="number"
              step="any"
              {...register("latitude", { valueAsNumber: true })}
              className="w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-500">Longitude</label>
            <input
              type="number"
              step="any"
              {...register("longitude", { valueAsNumber: true })}
              className="w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-500">Landmark / Street</label>
            <input
              type="text"
              placeholder="Ward / Street name"
              {...register("address")}
              className="w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
            />
          </div>
        </div>
      </div>

      <div className="flex items-start gap-2">
        <input
          id="consent"
          type="checkbox"
          {...register("consent_granted")}
          className="mt-1 rounded border-slate-300 text-civic-600 focus:ring-civic-600"
        />
        <label htmlFor="consent" className="text-xs text-slate-600">
          I confirm this photograph depicts a public civic/environmental issue and consent to location &
          AI-assisted triage processing in accordance with LetsFixUP privacy guidelines.
        </label>
      </div>
      {errors.consent_granted && (
        <p className="text-xs text-rose-600">{errors.consent_granted.message}</p>
      )}

      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-civic-700 px-4 py-3 text-sm font-semibold text-white hover:bg-civic-900 disabled:opacity-60"
      >
        {isOnline ? <Send className="w-4 h-4" /> : <Save className="w-4 h-4" />}
        {isSubmitting
          ? "Submitting Report..."
          : isOnline
          ? "Submit Civic Report"
          : "Save Offline Draft"}
      </button>
    </form>
  );
};
