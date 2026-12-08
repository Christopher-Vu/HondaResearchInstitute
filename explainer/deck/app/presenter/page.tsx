import { PresenterView } from "@/deck/PresenterView";
import { slides } from "@/slides";

export default function Presenter() {
  return <PresenterView slides={slides} />;
}
