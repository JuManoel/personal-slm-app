import { httpAccess } from "@/app/users/provider"
import { createAccessService } from "@/app/users/services/accessService"

export const accessService = createAccessService(httpAccess)
