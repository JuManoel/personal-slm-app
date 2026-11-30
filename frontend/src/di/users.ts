import { httpAccess } from "@/app/users/provider/access"
import { createAccessService } from "@/app/users/services/accessService"

export const accessService = createAccessService(httpAccess)
