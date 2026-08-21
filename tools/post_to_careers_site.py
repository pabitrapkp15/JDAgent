"""Provide an approval-protected stub for careers-site publishing."""


def post_to_careers_site(jd: str, questions: list[str], approved: bool) -> dict:
	"""Mock-post an approved JD or reject the request before any action."""
	if not approved:
		raise RuntimeError("Cannot post without human approval")

	print("Mock confirmation: approved JD posted to the careers site.")
	return {"status": "posted", "jd": jd, "questions": questions}
