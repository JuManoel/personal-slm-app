db = db.getSiblingDB("slm")
db.createUser({
  user: "slm_app",
  pwd: "slm_app",
  roles: [{ role: "readWrite", db: "slm" }],
})
