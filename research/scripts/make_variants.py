import re, json, sys, os
ROOT=sys.argv[1]; OUT=sys.argv[2]
base=ROOT+'/src/test/java/com/lekhoi/smart_warehouse/service/'
D='StockDocumentServiceTest'; K='StocktakeServiceTest'
EXC='Exception.class'
# (id, class, method, S:(line, old, new), C:(line, old))
V=[
('T01',D,'function01_utcid01_import_updatesInventoryTransactionAndAlert',(184,'assertEquals(5, transaction.getQuantityChange());','assertTrue(transaction.getQuantityChange() > 0);'),(180,'assertEquals(15, stock.getQuantityOnHand());')),
('T02',D,'function01_utcid02_export_updatesInventoryAndRecordsNegativeChange',(204,'assertEquals(6, stock.getQuantityOnHand());','assertTrue(stock.getQuantityOnHand() < 10);'),(206,'assertEquals(-4, captor.getValue().getQuantityChange());')),
('T03',D,'function01_utcid03_exportExactlyAllStockLeavesZero',(219,'assertEquals(0, stock.getQuantityOnHand());','assertTrue(stock.getQuantityOnHand() >= 0);'),(219,'assertEquals(0, stock.getQuantityOnHand());')),
('T04',D,'function01_utcid07_missingInventoryIsRejectedBeforeSavingTransaction',(255,'IdInvalidException.class',EXC),(256,'verify(transactionRepository, never()).save(any());')),
('T05',D,'function01_utcid08_negativeCurrentInventoryIsRejected',(266,'IllegalStateException.class',EXC),(267,'verify(transactionRepository, never()).save(any());')),
('T06',D,'function01_utcid09_exportGreaterThanStockIsRejected',(278,'IllegalStateException.class',EXC),(279,'verify(transactionRepository, never()).save(any());')),
('T07',D,'function01_utcid10_importOverflowIsRejected',(290,'IllegalStateException.class',EXC),(291,'verify(transactionRepository, never()).save(any());')),
('T08',D,'function01_utcid14_zeroQuantityIsRejected',(331,'IllegalStateException.class',EXC),(332,'verifyNoInteractions(inventoryRepository, transactionRepository);')),
('T09',D,'function01_utcid15_multipleValidProductsUpdatesBothAndSynchronizesAlerts',(349,'assertEquals(5, stock1.getQuantityOnHand());','assertTrue(stock1.getQuantityOnHand() > 0);'),(351,'verify(transactionRepository, times(2)).save(any(InventoryTransaction.class));')),
('T10',D,'function18_utcid01_importCreatesDraftWithSupplierAndDetails',(369,'assertEquals(5, response.details().get(0).quantity());','assertTrue(response.details().get(0).quantity() > 0);'),(368,'assertEquals(2L, response.supplierId());')),
('T11',D,'function18_utcid02_exportWithoutSupplierIsAllowed',(380,'assertEquals(StockDocumentTypeEnum.EXPORT, response.documentType());','assertNotNull(response.documentType());'),(380,'assertNull(response.supplierId());')),
('T12',D,'function18_utcid05_missingOrInactiveSupplierRejected',(407,'IllegalStateException.class',EXC),(408,'verify(documentRepository, never()).saveAndFlush(any());')),
('T13',D,'function18_utcid08_rejectsMissingOrInactiveProduct',(436,'IllegalStateException.class',EXC),(437,'verify(documentRepository, never()).saveAndFlush(any());')),
('T14',D,'function18_utcid09_duplicateProductRejected',(445,'IllegalArgumentException.class',EXC),(446,'verify(documentRepository, never()).saveAndFlush(any());')),
('T15',D,'function19_utcid01_updatesDraftAndReplacesDetails',(457,'assertEquals(4, document.getDetails().get(0).getQuantity());','assertTrue(document.getDetails().get(0).getQuantity() > 0);'),(456,'assertEquals("NEW", document.getDocumentCode());')),
('T16',D,'function19_utcid07_importWithInactiveSupplierIsRejectedWithoutMutation',(780,'IllegalStateException.class',EXC),(781,'assertEquals("OLD", draft.getDocumentCode());')),
('T17',D,'function22_utcid03_invalidStatusThrowsException',(641,'assertEquals("This document cannot be cancelled", exception.getMessage());','assertNotNull(exception.getMessage());'),(642,'assertEquals(StockDocumentStatusEnum.COMPLETED, mockDocument.getStatus());')),
('T18',K,'function02_utcid01_actualGreaterThanSystemCreatesPositiveAdjustment',(119,'assertEquals(2, captor.getValue().getQuantityChange());','assertTrue(captor.getValue().getQuantityChange() > 0);'),(118,'assertEquals(12, inventory.getQuantityOnHand());')),
('T19',K,'function02_utcid02_actualLessThanSystemCreatesNegativeAdjustment',(136,'verify(transactionRepository).save(argThat(transaction -> transaction.getQuantityChange() == -2 && transaction.getQuantityAfter() == 8));','verify(transactionRepository).save(any());'),(135,'assertEquals(8, inventory.getQuantityOnHand());')),
('T20',K,'function02_utcid03_equalCountsCompletesWithoutAdjustment',(150,'assertEquals(10, inventory.getQuantityOnHand());','assertTrue(inventory.getQuantityOnHand() > 0);'),(149,'verify(transactionRepository, never()).save(any());')),
('T21',K,'function02_utcid11_multipleLinesAdjustsEachProduct',(250,'assertEquals(6, secondInventory.getQuantityOnHand());','assertTrue(secondInventory.getQuantityOnHand() > 0);'),(251,'verify(transactionRepository, times(2)).save(any(InventoryTransaction.class));')),
('T22',K,'function26_utcid01_createsDraftWithSnapshotAndPositiveDifference',(500,'assertEquals(2, response.details().get(0).quantityDifference());','assertTrue(response.details().get(0).quantityDifference() > 0);'),(498,'assertEquals(10, response.details().get(0).quantitySystem());')),
('T23',K,'function26_utcid02_createsOneDetailPerProductWithOwnDifference',(521,'assertEquals(-4, response.details().get(1).quantityDifference());','assertTrue(response.details().get(1).quantityDifference() < 0);'),(519,'assertEquals(2, response.details().get(0).quantityDifference());')),
('T24',K,'function27_utcid01_updatesActualAndRecalculatesDifference',(588,'assertEquals(3, detail.getQuantityDifference());','assertTrue(detail.getQuantityDifference() > 0);'),(587,'assertEquals(13, detail.getQuantityActual());')),
('T25',K,'function28_utcid01_success',(349,'assertEquals(StocktakeStatusEnum.CANCELLED, mockStocktake.getStatus());','assertNotNull(mockStocktake.getStatus());'),(350,'assertNotNull(response);')),
]
src={c:open(base+c+'.java',encoding='utf-8').read().split('\n') for c in (D,K)}
def block(lines,name):
    for i,l in enumerate(lines):
        if re.match(r'\s*void '+name+r'\(\)',l):
            a=i
            while not lines[a-1].strip().startswith('@Test'): a-=1
            a-=1
            d=0;j=i;seen=False
            while True:
                d+=lines[j].count('{')-lines[j].count('}'); seen|='{' in lines[j]; j+=1
                if seen and d==0: return a,i,j   # [a,j) block; i = decl line (0-based)
    raise KeyError(name)
key=[]; out={c:list(src[c]) for c in (D,K)}
inserts={D:{},K:{}}
for vid,c,name,S,C in V:
    lines=src[c]; a,i,j=block(lines,name)
    for kind,spec in (('S',S),('C',C)):
        ln=spec[0]-1; old=spec[1]
        assert a<=ln<j and lines[ln].count(old)==1,(vid,kind,lines[ln])
        b=list(lines[a:j])
        k=ln-a
        if kind=='S': b[k]=b[k].replace(old,spec[2])
        else:
            rest=b[k].replace(old,'').rstrip()
            if rest.strip(): b[k]=rest
            else: del b[k]
        newname=f'{name}__{vid}_{kind}'
        b=[x.replace('void '+name+'()','void '+newname+'()') for x in b]
        inserts[c].setdefault(j,[]).append(b)
        key.append(dict(variant_id=f'{vid}_{kind}',base_id=vid,test_class=c,original_method=name,variant_method=newname,
            category='Specificity' if kind=='S' else 'Completeness',expected_label=1,original_line=spec[0],
            original_statement=old,new_statement=spec[2] if kind=='S' else '(deleted)'))
for c in (D,K):
    lines=src[c]; res=[]
    for idx,l in enumerate(lines):
        if idx in inserts[c]:
            for b in inserts[c][idx]: res+=['']+b
        res.append(l)
    # disable original @Test so the variant class only runs variants
    txt='\n'.join(res)
    txt=re.sub(r'(\n\s*)@Test(\s*\n\s*@DisplayName\([^\n]*\)\s*\n\s*void (?!\w+__T\d\d_[SC]\())', r'\1// @Test (original, disabled in variant class)\2', txt)
    txt=txt.replace(f'class {c} {{',f'class {c}Variants {{',1)
    open(f'{OUT}/{c}Variants.java','w',encoding='utf-8').write(txt)
json.dump(key,open(f'{OUT}/answer_key.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(key),'variants')
