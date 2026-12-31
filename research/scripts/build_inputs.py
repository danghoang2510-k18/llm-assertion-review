# Build REVIEW_INPUT_Txx.txt packages (one per dataset method). Answer key is NOT included.
import json, re, sys, os
ROOT=sys.argv[1]; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
J=lambda *p: os.path.join(ROOT,*p)
MAIN=J('src/main/java/com/lekhoi/smart_warehouse'); TEST=J('src/test/java/com/lekhoi/smart_warehouse/service')
key=json.load(open(J('research/dataset/dataset_answer_key.json'),encoding='utf-8'))
UC={
'UC-03':('FR-03','Lập phiếu nhập kho','Phiếu nhập và giao dịch được lưu; số lượng tồn tăng tương ứng.',
 ['Mô tả: Ghi nhận hàng nhập kho theo thông tin phiếu và các dòng sản phẩm, sau đó cập nhật tồn kho.',
  'Hậu điều kiện: Phiếu nhập, chi tiết phiếu và giao dịch nhập được lưu; tồn kho tăng theo số lượng đã ghi nhận.',
  'Luồng chính (bước 3–5): Hệ thống kiểm tra dữ liệu phiếu, sản phẩm và nhà cung cấp. Người dùng xác nhận ghi nhận phiếu. Hệ thống lưu phiếu/giao dịch, cập nhật tồn kho và thông báo thành công.',
  'Luồng thay thế: Thông tin phiếu, sản phẩm hoặc nhà cung cấp không hợp lệ: hệ thống thông báo lỗi và yêu cầu chỉnh sửa.',
  'Ràng buộc nghiệp vụ: Chỉ ghi nhận khi các trường bắt buộc và dòng sản phẩm hợp lệ; số lượng phải đáp ứng ràng buộc hệ thống.']),
'UC-04':('FR-04','Lập phiếu xuất kho','Hệ thống kiểm tra tồn khả dụng; không ghi nhận nếu dữ liệu không hợp lệ hoặc thiếu tồn.',
 ['Mô tả: Ghi nhận hàng xuất kho sau khi hệ thống kiểm tra dữ liệu phiếu và số lượng tồn khả dụng.',
  'Hậu điều kiện: Phiếu xuất được lưu và lượng tồn được giảm đúng theo số lượng xuất đã xác nhận.',
  'Luồng chính (bước 3–5): Hệ thống kiểm tra dữ liệu và truy vấn tồn kho khả dụng. Hệ thống xác định dữ liệu hợp lệ và tồn kho đủ. Người dùng xác nhận ghi nhận; hệ thống lưu phiếu/giao dịch, trừ tồn và thông báo thành công.',
  'Luồng thay thế: Dữ liệu không hợp lệ hoặc tồn kho không đủ: hệ thống thông báo lỗi và không ghi nhận phiếu.',
  'Ràng buộc nghiệp vụ: Không cho xuất vượt tồn khả dụng theo quy tắc nghiệp vụ; tồn kho phải được cập nhật sau khi giao dịch được ghi nhận.']),
'UC-09':('FR-09','Kiểm kê và điều chỉnh tồn kho','Tính chênh lệch giữa tồn hệ thống và số đếm; lưu điều chỉnh sau xác nhận hợp lệ.',
 ['Mô tả: So sánh số lượng thực tế với số lượng hệ thống, tính chênh lệch và ghi nhận giao dịch điều chỉnh sau xác nhận.',
  'Hậu điều kiện: Kết quả kiểm kê và giao dịch điều chỉnh được lưu; lượng tồn cập nhật theo kết quả đã duyệt.',
  'Luồng chính (bước 3–6): Hệ thống truy vấn lượng tồn hệ thống. Hệ thống kiểm tra số đếm và tính chênh lệch. Hiển thị tồn hệ thống, số đếm và chênh lệch để người dùng xác nhận. Lưu kết quả kiểm kê/giao dịch điều chỉnh, cập nhật tồn và thông báo kết quả.',
  'Luồng thay thế: Số đếm không hợp lệ: hệ thống thông báo lỗi và yêu cầu nhập lại.',
  'Ràng buộc nghiệp vụ: Số lượng kiểm kê phải hợp lệ; mọi thay đổi tồn kho cần có giao dịch điều chỉnh để truy vết.'])}
TS={
'TS-FR03-01':('Lập phiếu với nhà cung cấp, sản phẩm và số lượng dương hợp lệ.','Phiếu được lưu; giao dịch nhập được ghi nhận; tồn tăng đúng số lượng.'),
'TS-FR03-02':('Phiếu có nhiều dòng sản phẩm hợp lệ.','Từng dòng chi tiết lưu đúng; tồn của mỗi sản phẩm tăng đúng theo dòng tương ứng.'),
'TS-FR03-03':('Thiếu nhà cung cấp/sản phẩm hoặc tham chiếu đến đối tượng không tồn tại.','Từ chối ghi nhận; dữ liệu không hợp lệ không tạo giao dịch và không làm thay đổi tồn.'),
'TS-FR03-04':('Số lượng nhập bằng 0, âm hoặc sai định dạng.','Hệ thống từ chối dữ liệu theo quy tắc số lượng; yêu cầu người dùng sửa.'),
'TS-FR03-05':('Lỗi xảy ra trước khi lưu hoàn tất.','Không để phiếu/chi tiết/giao dịch/tồn kho ở trạng thái cập nhật một phần.'),
'TS-FR04-01':('Xuất số lượng nhỏ hơn tồn khả dụng.','Phiếu xuất được ghi nhận; tồn giảm đúng bằng lượng xuất.'),
'TS-FR04-02':('Xuất số lượng bằng tồn khả dụng.','Theo quy tắc không cho âm kho, giao dịch được chấp nhận và tồn còn 0.'),
'TS-FR04-03':('Xuất nhiều hơn tồn khả dụng.','Từ chối ghi nhận; tồn không đổi; có thông báo không đủ hàng.'),
'TS-FR04-04':('Số lượng xuất bằng 0, âm hoặc không phải số nguyên hợp lệ theo quy định.','Từ chối ghi nhận và không thay đổi tồn kho.'),
'TS-FR04-05':('Sau khi xuất thành công, đối chiếu phiếu, chi tiết, giao dịch và tồn.','Các dữ liệu liên quan nhất quán; mức giảm tồn khớp số lượng được xác nhận.'),
'TS-FR09-01':('Số đếm thực tế lớn hơn tồn hệ thống.','Chênh lệch được tính đúng; sau xác nhận hợp lệ, tồn tăng theo chính sách điều chỉnh.'),
'TS-FR09-02':('Số đếm thực tế nhỏ hơn tồn hệ thống.','Chênh lệch được tính đúng; sau xác nhận hợp lệ, tồn giảm theo chính sách điều chỉnh.'),
'TS-FR09-03':('Số đếm thực tế bằng tồn hệ thống.','Chênh lệch bằng 0; hệ thống xử lý đúng theo quy tắc đã định, không phát sinh tăng/giảm sai.'),
'TS-FR09-04':('Số đếm không hợp lệ hoặc người dùng hủy trước khi xác nhận.','Không ghi nhận điều chỉnh; tồn kho giữ nguyên; hiển thị thông báo phù hợp nếu dữ liệu không hợp lệ.'),
'TS-FR09-05':('Sau điều chỉnh thành công, kiểm tra lịch sử giao dịch.','Có bản ghi truy vết điều chỉnh nếu thiết kế lưu lịch sử như yêu cầu dữ liệu.')}
# id: (UC list, TS list, mapping status, note)
MAP={
'T01':(['UC-03'],['TS-FR03-01'],'Direct',''),
'T02':(['UC-04'],['TS-FR04-01','TS-FR04-05'],'Direct',''),
'T03':(['UC-04'],['TS-FR04-02'],'Direct',''),
'T04':(['UC-03','UC-04'],['TS-FR03-03'],'Partial','The scenario (inventory record missing for a document product at confirmation) is a reference to a non-existent object; no TS row describes it exactly.'),
'T05':(['UC-03','UC-04'],['TS-FR04-03','TS-FR03-05'],'Partial','No TS row describes a negative current inventory value; the closest rows describe rejection without changing stock.'),
'T06':(['UC-04'],['TS-FR04-03'],'Direct',''),
'T07':(['UC-03'],['TS-FR03-04'],'Partial','TS-FR03-04 covers invalid import quantities; integer overflow of the resulting stock is not described explicitly.'),
'T08':(['UC-03','UC-04'],['TS-FR03-04','TS-FR04-04'],'Direct',''),
'T09':(['UC-03'],['TS-FR03-02'],'Direct',''),
'T10':(['UC-03'],['TS-FR03-01'],'Partial','The target method creates a DRAFT document; inventory/transaction effects happen at a later confirmation step.'),
'T11':(['UC-04'],['TS-FR04-01'],'Partial','The target method creates a DRAFT export document; inventory/transaction effects happen at a later confirmation step.'),
'T12':(['UC-03'],['TS-FR03-03'],'Direct',''),
'T13':(['UC-03','UC-04'],['TS-FR03-03'],'Partial','The test uses an EXPORT document; TS-FR03-03 is written for import documents, UC-04 alternative flow covers invalid export data.'),
'T14':(['UC-03','UC-04'],['TS-FR03-03'],'Partial','Duplicate product lines are covered only by the general constraint that product lines must be valid.'),
'T15':(['UC-03','UC-04'],['TS-FR03-02'],'Partial','Updating a DRAFT document is not described by a dedicated TS row.'),
'T16':(['UC-03'],['TS-FR03-03'],'Partial','The target method updates a DRAFT document; TS-FR03-03 describes rejection of invalid supplier data.'),
'T17':(['UC-03','UC-04'],[],'No direct mapping','No TS row covers cancelling a document; only the general document lifecycle in UC-03/UC-04 applies.'),
'T18':(['UC-09'],['TS-FR09-01','TS-FR09-05'],'Direct',''),
'T19':(['UC-09'],['TS-FR09-02','TS-FR09-05'],'Direct',''),
'T20':(['UC-09'],['TS-FR09-03'],'Direct',''),
'T21':(['UC-09'],['TS-FR09-01','TS-FR09-02'],'Direct',''),
'T22':(['UC-09'],['TS-FR09-01'],'Partial','The target method creates a DRAFT stocktake (snapshot and difference); adjustment happens at confirmation.'),
'T23':(['UC-09'],['TS-FR09-01','TS-FR09-02'],'Partial','The target method creates a DRAFT stocktake with two lines; adjustment happens at confirmation.'),
'T24':(['UC-09'],['TS-FR09-01'],'Partial','The target method updates a DRAFT stocktake and recalculates the difference.'),
'T25':(['UC-09'],['TS-FR09-04'],'Direct','')}
PROD={'StockDocumentServiceTest':'service/StockDocumentService.java','StocktakeServiceTest':'service/StocktakeService.java'}
PMETHOD={'function01':'handleConfirmDocument','function18':'handleCreateDocument','function19':'handleUpdateDraft','function22':'handleCancelDocument',
 'function02':'handleConfirmStocktake','function26':'handleCreateStocktake','function27':'handleUpdateDraft','function28':'handleCancelStocktake'}
TYPES_DOC=['domain/entity/Inventory.java','domain/entity/InventoryTransaction.java','domain/entity/StockDocument.java','domain/entity/StockDocumentDetail.java','domain/entity/Product.java','domain/entity/Supplier.java','domain/dto/StockDocumentDTO.java',
 'repository/InventoryRepository.java','repository/InventoryTransactionRepository.java','repository/StockDocumentRepository.java','repository/ProductRepository.java','repository/SupplierRepository.java',
 'util/constant/StockDocumentStatusEnum.java','util/constant/StockDocumentTypeEnum.java','util/constant/InventoryTransactionTypeEnum.java','util/constant/ProductStatusEnum.java','util/constant/SupplierStatusEnum.java','util/error/ExceptionCustom/IdInvalidException.java']
TYPES_ST=['domain/entity/Inventory.java','domain/entity/InventoryTransaction.java','domain/entity/Stocktake.java','domain/entity/StocktakeDetail.java','domain/entity/Product.java','domain/dto/StocktakeDTO.java',
 'repository/InventoryRepository.java','repository/InventoryTransactionRepository.java','repository/StocktakeRepository.java','repository/ProductRepository.java',
 'util/constant/StocktakeStatusEnum.java','util/constant/InventoryTransactionTypeEnum.java','util/constant/ProductStatusEnum.java','util/error/ExceptionCustom/IdInvalidException.java']
def rd(p): return open(p,encoding='utf-8').read().replace('\r\n','\n')
def numbered(lines,start=1): return '\n'.join(f'{i:4d} | {l}' for i,l in enumerate(lines,start))
def block_end(L,i):
    d=0;seen=False;j=i
    while True:
        d+=L[j].count('{')-L[j].count('}'); seen|='{' in L[j]; j+=1
        if seen and d==0: return j
def scaffold(cls,method):
    L=rd(os.path.join(TEST,cls+'.java')).split('\n')
    outer=next(i for i,l in enumerate(L) if re.match(r'(public\s+)?class '+cls,l.strip()))
    tgt=next(i for i,l in enumerate(L) if re.match(r'\s*void '+method+r'\(\)',l))
    # nested class containing target
    nest=max(i for i,l in enumerate(L) if re.match(r'\s+class \w+',l) and i<tgt)
    nstart=nest
    while L[nstart-1].strip().startswith('@'): nstart-=1
    nend=block_end(L,nest)
    keep=set(range(0,outer+1))|set(range(nstart,nest+1))|{nend-1}
    i=nest+1
    while i<nend-1:
        l=L[i]
        if l.strip().startswith('@Test'):
            a=i; m=i
            while not re.match(r'\s*void \w+\(',L[m]): m+=1
            e=block_end(L,m)
            if m==tgt: keep|=set(range(a,e)); tgt_range=(a+1,e)
            i=e; continue
        if re.match(r'\s+(private|public|protected|void|static|@BeforeEach|@AfterEach|@Mock|@InjectMocks|@Captor)',l) or l.strip().startswith('@'):
            # member: field (single line) or method/annotation block
            m=i
            while L[m].strip().startswith('@') and '(' not in L[m].split('@',1)[1][:0] and not re.search(r'[;{]\s*$',L[m]): m+=1
            if L[m].rstrip().endswith(';'): keep|=set(range(i,m+1)); i=m+1; continue
            e=block_end(L,m); keep|=set(range(i,e)); i=e; continue
        i+=1
    out=[];prev=-2
    for k in sorted(keep):
        if prev>=0 and k!=prev+1:
            gap=L[prev+1:k]
            if all(not g.strip() for g in gap): out+= [f'{j+1:4d} | ' for j in range(prev+1,k)]
            else: out.append('     | ... (other test methods of this class omitted) ...' if prev>outer else '     | ...')
        out.append(f'{k+1:4d} | {L[k]}'); prev=k
    out.append('     | }  // end of outer test class')
    return '\n'.join(out), tgt_range, '\n'.join(f'{k:4d} | {L[k-1]}' for k in range(tgt_range[0],tgt_range[1]+1))
for k in key:
    tid=k['id']; cls=k['test_class']; m=k['method']
    ucs,tss,status,note=MAP[tid]
    sc,(a,b),target=scaffold(cls,m)
    fn=m.split('_')[0]; pm=PMETHOD[fn]
    prod_rel=PROD[cls]; prod=rd(os.path.join(MAIN,prod_rel)).split('\n')
    module='Stock Document' if cls.startswith('StockDocument') else 'Stocktake'
    types=TYPES_DOC if module=='Stock Document' else TYPES_ST
    req=[]
    for u in ucs:
        fr,title,crit,lines=UC[u]
        req.append(f'- {u}: {title} (SRS, Bảng mô tả Use Case) / {fr} — Tiêu chí kiểm thử: {crit}')
        req+= [f'    • {x}' for x in lines]
    tsl=[f'- {t}: Điều kiện: {TS[t][0]} | Kết quả mong đợi: {TS[t][1]}' for t in tss] or ['- (none)']
    parts=[f'REVIEW_INPUT_{tid}.txt','',
'[1. TEST IDENTIFICATION]',
f'- Dataset Test ID (T01–T25): {tid}',
f'- Module (Stock Document / Stocktake): {module}',
'- Repository/project: smart-warehouse-management (Smart Warehouse Management System)',
'- Git branch and commit/hash: local research snapshot (base commit ea02bf9)',
f'- Test class: com.lekhoi.smart_warehouse.service.{cls}',
f'- Target test method: {m}',
f'- Test source file and exact line range: src/test/java/com/lekhoi/smart_warehouse/service/{cls}.java, lines {a}–{b}',
f'- Production class/method under test: com.lekhoi.smart_warehouse.service.{prod_rel.split("/")[1][:-5]}#{pm}','',
'[2. REQUIREMENT MAPPING]',
f'- Mapping status (Direct / Partial / No direct mapping / Conflict): {status}',
'- Primary SRS Use Case(s), Functional Requirement(s) and exact excerpts:',*req,
'- Primary Test Specification ID(s) with test condition and exact expected result:',*tsl,
'- Any additional approved acceptance criteria or method contract: None supplied.',
f'- Known ambiguity or discrepancy between SRS and Test Specification: {note or "None identified."}','',
'[3. TARGET UNIT TEST AND TEST-CLASS CONTEXT]',
'- Complete target test method:','```java',target,'```',
'- Test-class scaffold (imports, nested class, mocks, fixtures, helpers and lifecycle methods); other test methods omitted:','```java',sc,'```','',
'[4. PRODUCTION CODE]',f'- Full production class (src/main/java/com/lekhoi/smart_warehouse/{prod_rel}); the method under test is {pm}:','```java',numbered(prod),'```','',
'[5. RELATED TYPES AND DEPENDENCIES]',
'- Mocked in the test: all repositories, LowStockAlertService and AuthorityService (Mockito @Mock); the service under test is real (@InjectMocks). Entities/DTOs are real objects.',
'- LowStockAlertService (mocked) relevant public method: public void synchronizeForProduct(Long productId)']
    for t in types:
        parts+= [f'// ===== src/main/java/com/lekhoi/smart_warehouse/{t} =====','```java',rd(os.path.join(MAIN,t)).strip(),'```']
    parts+=['','[6. FRAMEWORK AND PROJECT CONTEXT]','- Java version: Java 23','- Spring Boot version: 3.5.10','- JUnit version/configuration: JUnit Jupiter (JUnit 5), nested test classes with MockitoExtension',
'- Mockito version: as managed by spring-boot-starter-test (Spring Boot 3.5.10)','- Build/test platform: Gradle 8.14.4 / JUnit Platform','- Other relevant project conventions: service-level unit tests with mocked repositories; no database is used in these tests.','',
'[7. ADDITIONAL NOTES]','- Any source-version differences: None.','- Any related behavior intentionally outside this target method\'s responsibility: None supplied.','- Other material context: None.']
    open(os.path.join(OUT,f'REVIEW_INPUT_{tid}.txt'),'w',encoding='utf-8').write('\n'.join(parts)+'\n')
print('built',len(key))
