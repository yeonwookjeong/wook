import { shareImage } from "@/lib/og";

export const alt = "훈도사주 새해 덕담 카드";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function Image() {
  return shareImage({ top: "정 훈도의 새해 복주머니", big: "그대 몫의 덕담이 도착하였사옵니다", small: "이름과 띠만 넣으면 바로 나오옵니다" });
}
