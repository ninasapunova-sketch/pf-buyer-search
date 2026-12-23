import extra from "./additional-photos.json";
import snapshot from "./marina-photos.json";

// Approved scrape snapshot only. The parent key is a digest of the storage
// folder encoding listings.id. Do not join by address, result rank or price.
type Photo = { sha256: string; source: string };
export const approvedPhotos: Record<string, Record<number, Photo>> = { ...snapshot, ...extra };
export const photoSources = new Map(
  Object.values(approvedPhotos).flatMap(frames =>
    Object.values(frames).map(photo => [photo.sha256, photo.source] as const)
  )
);
