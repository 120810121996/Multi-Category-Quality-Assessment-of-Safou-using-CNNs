import { useQuery } from "@tanstack/react-query";
import { predictionsApi } from "../api/predictions";

/** Les images de l'API exigent le jeton : on les charge via axios puis on les affiche en blob. */
export default function AuthImage({ predictionId, alt = "", className = "" }) {
  const { data: url } = useQuery({
    queryKey: ["image", predictionId],
    queryFn: async () => URL.createObjectURL(await predictionsApi.imageBlob(predictionId)),
    staleTime: Infinity,
    gcTime: 5 * 60 * 1000,
  });
  return url ? (
    <img src={url} alt={alt} className={className} />
  ) : (
    <div className={`img-placeholder ${className}`} aria-hidden="true" />
  );
}
