from backend.app.services.rsid_verification_service import RsidVerificationService

# 1. G>A,C multiallelic
res_ga = RsidVerificationService.verify_variant('12', 123621783, 'G', 'A', 'rs200304161')
res_gc = RsidVerificationService.verify_variant('12', 123621783, 'G', 'C', 'rs200304161')
print('1. Multiallelic G>A:', res_ga.status, res_ga.confirmed_rs_id, res_ga.source_vcf_id)
print('   Multiallelic G>C:', res_gc.status, res_gc.confirmed_rs_id, res_gc.source_vcf_id)

# 2. No authoritative identifier
res_novel = RsidVerificationService.verify_variant('1', 155205500, 'A', 'G', '.')
print('2. No ID:', res_novel.status, res_novel.confirmed_rs_id, res_novel.source_vcf_id)

# 3. Confirmed exact match
res_exact = RsidVerificationService.verify_variant('17', 43093215, 'TAC', 'T', 'rs886040024')
print('3. Exact match:', res_exact.status, res_exact.confirmed_rs_id, res_exact.source_vcf_id)

# 4. GRCh38 coordinate mismatch
res_coord_mismatch = RsidVerificationService.verify_variant('12', 99999999, 'G', 'A', 'rs200304161')
print('4. Coordinate mismatch:', res_coord_mismatch.status, res_coord_mismatch.confirmed_rs_id)
res_ref_mismatch = RsidVerificationService.verify_variant('12', 123621783, 'T', 'A', 'rs200304161')
print('   REF mismatch:', res_ref_mismatch.status, res_ref_mismatch.confirmed_rs_id)
