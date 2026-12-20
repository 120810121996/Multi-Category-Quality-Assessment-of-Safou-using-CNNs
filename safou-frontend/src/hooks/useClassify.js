import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import imageCompression from "browser-image-compression";
import { predictionsApi } from "../api/predictions";

// Le modèle redimensionne en 224x224 : inutile d'envoyer plus de 640 px
const COMPRESSION = { maxWidthOrHeight: 640, maxSizeMB: 1, useWebWorker: true, fileType: "image/jpeg" };

export function useClassify() {
  const queryClient = useQueryClient();
  const [prediction, setPrediction] = useState(null);

  const predict = useMutation({
    mutationFn: async (file) => {
      let toSend = file;
      try {
        toSend = await imageCompression(file, COMPRESSION);
      } catch {
        // en cas d'échec de compression, on envoie l'original
      }
      return predictionsApi.create(toSend);
    },
    onSuccess: (data) => {
      setPrediction(data);
      queryClient.invalidateQueries({ queryKey: ["predictions"] });
    },
  });

  const validate = useMutation({
    mutationFn: ({ id, classId }) => predictionsApi.validate(id, classId),
    onSuccess: (data) => {
      setPrediction(data);
      queryClient.invalidateQueries({ queryKey: ["predictions"] });
      queryClient.invalidateQueries({ queryKey: ["stats"] });
    },
  });

  const reset = () => {
    setPrediction(null);
    predict.reset();
    validate.reset();
  };

  return { prediction, predict, validate, reset };
}
