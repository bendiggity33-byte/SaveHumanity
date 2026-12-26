# Kalshi DEMO order reconciliation (incident #182)

Read-only audit: demo account orders vs repo-recorded trades.
No orders placed/cancelled; canonical state untouched.

- Kalshi orders seen: **71** (positions: 0; status queries ok: resting,filled,canceled)
- Repo-recorded trades: **10**
- Matched (recorded AND on Kalshi): **0**
- **UNRECORDED on repo: 71**
- Recorded but not seen on Kalshi: 10

## Unrecorded orders (need persisting by canonical owner)

- order `01a2b45c-1f90-7310-91c7-22b3233c8f09` (client_order_id `sh-0c8d3a19922adc76afda8497`) sell KXNBAGAME-26DEC27CHAMIA-CHA x? @ ? — status=resting, created ?, attributed runs: none
- order `01a2af72-a198-7b25-a82b-6ebb8748b3a4` (client_order_id `5cb57f74b0fa7b8b`) buy KXNCAAFGAME-27JAN02OHIONDSU-OHIO x? @ ? — status=resting, created ?, attributed runs: none
- order `01a2af72-9db0-77b7-b4cc-a46bab1bb7a2` (client_order_id `b2d2815174271240`) buy KXNCAAFGAME-26DEC28ARMYVT-VT x? @ ? — status=resting, created ?, attributed runs: none
- order `01a2af72-9db0-77aa-ab37-5097eec2b7fd` (client_order_id `56b4d0658e238e62`) buy KXNCAAFGAME-26DEC28DUKEARIZ-DUKE x? @ ? — status=resting, created ?, attributed runs: none
- order `01a2af4c-0e98-733e-8fb7-86cef15434b4` (client_order_id `7381574b1e533cd1`) buy KXNCAAFGAME-26DEC31FLANEB-NEB x? @ ? — status=resting, created ?, attributed runs: none
- order `01a2af4c-0e98-72a4-a221-fdd51813f29b` (client_order_id `9a62876dfceb9965`) buy KXNCAAFGAME-26DEC30LOUAUB-LOU x? @ ? — status=resting, created ?, attributed runs: none
- order `01a2ab0f-5b00-7356-9206-582004a80506` (client_order_id `probe-v2-no-1`) sell KXNBAGAME-26DEC29MIADAL-DAL x? @ ? — status=resting, created ?, attributed runs: none
- order `01a2b445-b930-7c6e-b456-542c5c6a15d4` (client_order_id `None`) buy KXNBAGAME-26DEC29LACIND-LAC x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2b42c-f558-7775-913c-3b7173fe1399` (client_order_id `dadbd696-f171-480b-8e37-94c08585f6a6`) buy KXHIGHMIA-26DEC27-B76.5 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2b42c-f558-75f8-b004-6f34318972cd` (client_order_id `45260ea6-1b09-43e9-81e5-978609ad228f`) buy KXHIGHLAX-26DEC27-B77.5 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2b428-07a0-7c2f-87f0-6f6f40b6c1b6` (client_order_id `S65-8aa3263eb7e1-N2-e6d2743f`) sell KXHIGHNY-26DEC26-B44.5 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2b034-b530-7267-ac3f-934ab60db744` (client_order_id `b66858fb-9281-50e6-8c7e-633b2df79cc1`) sell KXNBAGAME-26DEC28MINDEN-DEN x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af68-e568-76fd-be95-e0b11bb6d2d4` (client_order_id `b903b24b-9ed7-36f3-9a8c-4be5fe000f6b`) buy KXNBAGAME-26DEC27MINGSW-GSW x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af4c-0e98-7d69-9cd1-a9d45251a1b2` (client_order_id `4274081c02a0e0c1`) buy KXNBAGAME-26DEC25MIABOS-MIA x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af46-b768-7fc0-ba54-bd937434976e` (client_order_id `7f1c42b1931b5d04`) buy KXNBAGAME-26DEC29MILOKC-OKC x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af45-5bc0-757c-b6aa-5a7f23c3207d` (client_order_id `D-5c8b0bcdf790fa230033`) buy KXNBAGAME-26DEC25PHILAL-LAL x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af40-5e68-7161-a74d-1b4b6d7d1688` (client_order_id `Q7WX-5DD3FF-12B757D154`) sell KXHIGHAUS-26DEC26-B75.5 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af3f-7020-791f-bbd6-2263b774894d` (client_order_id `None`) buy KXNBAGAME-26DEC29MILOKC-OKC x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af38-6758-76e7-96bd-5f85ab80b487` (client_order_id `QS03-V5-7a9082a0ec82533eaed39ffd`) buy KXNFLGAME-27JAN02KCLAC-LAC x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af33-db48-70d0-af97-4560d8b85e3c` (client_order_id `313dfa72-d08d-2a22-1822-7145c7bd82f6`) buy KXNBAGAME-26DEC27MINGSW-GSW x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af31-5aa8-7971-90dd-c3d557d9de1b` (client_order_id `1908ae86-4dcb-a242-8c2f-4befcec201e3`) buy KXNBAGAME-26DEC27MINGSW-GSW x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af2f-5320-7805-b1fe-5bf5eb4d0d2d` (client_order_id `e4312cff-7ab8-d847-0d52-5aa8eb50bb09`) buy KXNBAGAME-26DEC27MINGSW-GSW x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af2a-abb8-7eeb-bb5a-65e71d6413e3` (client_order_id `9a62cd88-e2a3-557d-d80a-6a9b1cbf118a`) buy KXNBAGAME-26DEC27MINGSW-GSW x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af29-2518-740c-8847-2be97ae3d5eb` (client_order_id `Q7-5DD3FF-FC42DD508AF8`) buy KXNBAGAME-26DEC26PORWAS-POR x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af29-2130-7f60-9d99-baacefc6fb2a` (client_order_id `Q7-5DD3FF-3BBE2849C93F`) buy KXNBAGAME-26DEC26DETCHI-DET x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af29-2130-7878-b427-259ab5fa3bbd` (client_order_id `Q7-5DD3FF-63F5C7047F78`) buy KXNBAGAME-26DEC26INDUTA-IND x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af29-1d48-792b-a3dc-1d6f96814698` (client_order_id `Q7-5DD3FF-A9B6E288E140`) buy KXNBAGAME-26DEC29MILOKC-OKC x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af20-ef88-74a6-8d33-9a4d753e9c0c` (client_order_id `s09-e0b431717fe67c8504a4ee3b`) buy KXNFLGAME-25SEP07TBATL-DKCOPY-TB x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af1e-7aa0-75b1-957c-a48bcb726465` (client_order_id `0c176b87-3c03-5073-8b84-1b708b56003f`) buy KXNBAGAME-26DEC29MILOKC-OKC x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af1b-07d0-7f01-8f83-990e780f5575` (client_order_id `95b609eb-10c1-5809-80a7-e84e9643038f`) sell KXNBAPTS-26DEC25OKCMIN-MINTLYLES41-10 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af1b-07d0-7bbb-bcbe-b3883054ed6a` (client_order_id `1d46869a-5e3e-5bc6-bd37-83f806f58547`) sell KXNBAPTS-26DEC25OKCMIN-OKCNCLIFFORD10-5 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af1b-03e8-7b42-b7c9-44df17da11b5` (client_order_id `c798ff5f-6287-57e9-a161-2872b1275edc`) sell KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-30 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af17-eaf0-7135-95d7-226e5123a411` (client_order_id `f8d1a759-084c-5802-af29-f5aca78e997f`) sell KXNBAPTS-26DEC25MIABOS-MIAAWIGGINS22-10 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af17-db50-7879-81c8-0d3355676b7d` (client_order_id `06d7e6c6-5f3a-550c-8be8-aa465104c6e5`) sell KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2af17-db50-7d19-8aa0-04171895cad8` (client_order_id `4b39a3c6-6918-5bfd-9d8d-39f9ab404040`) sell KXNBAAST-26DEC25OKCMIN-OKCAMARA15-6 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aeed-0a60-7e4d-aed6-341dcc871877` (client_order_id `dbg-3e24cf1419`) sell KXNBAGAME-26DEC25PHILAL-LAL x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aeed-0a60-71a9-8d67-95943d38efd7` (client_order_id `dbg-0ecad551aa`) buy KXNBAGAME-26DEC25PHILAL-LAL x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ae67-9e20-7420-af48-3a8db1e29998` (client_order_id `T133P-2-1798222356`) buy KXNBAPTS-26DEC25PHILAL-LALSMAMUKELASHVILI54-15 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ae67-9e20-7d6d-93bf-50d2ef477459` (client_order_id `T133P-1-1798222356`) buy KXNBAPTS-26DEC25PHILAL-LALZWILLIAMS11-15 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ae67-9e20-7ab0-83f5-5533b09df3e9` (client_order_id `T133P-0-1798222356`) buy KXNBAPTS-26DEC25PHILAL-PHIASIMONS5-15 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ae59-84c0-7312-8f39-c5b8c3c26ad8` (client_order_id `s25a1-954506e464d2`) buy KXHIGHMIA-26DEC25-T67 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab26-26f0-7d3a-aab1-1b02c2299309` (client_order_id `52c17e12-ef7d-592e-9e80-8ac255ce302a`) buy KXNBAGAME-26DEC27INDDEN-IND x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab14-0650-75c1-8aeb-dfe997e359ba` (client_order_id `KL24F-7860112c7597`) sell KXNFLGAME-26DEC27TBATL-ATL x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab13-d770-7d8a-84e6-30cdb7364ce4` (client_order_id `KL24F-7cb5cd170ca7`) sell KXNFLGAME-27JAN03SEACAR-CAR x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab13-c7d0-782c-b19f-06f4d2a3e94b` (client_order_id `KL24F-d020d0caf9f4`) sell KXNFLGAME-26DEC27CARPIT-PIT x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab13-a4a8-75d6-a13b-136b62101693` (client_order_id `KL24F-d32191f459c6`) sell KXNFLGAME-27JAN02WASJAC-WAS x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab0f-9d68-7623-bbe7-fbc89d325fa0` (client_order_id `STRAT002-ccedbc19e28020304654`) sell KXNFLRECYDS-26DEC24HOUPHI-HOUFMOREAU87-20 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab0f-9980-7246-8eba-8f4e3ffeda2a` (client_order_id `STRAT002-1c2c912a1a1c7f291302`) buy KXNFLREC-26DEC24HOUPHI-PHIESTOWERS87-1 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab0f-9980-7686-bd88-80aef7924cd6` (client_order_id `STRAT002-b269a7a3be9098a42ab0`) sell KXNFLRSHYDS-26DEC24HOUPHI-HOUWMARKS4-90 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2ab0f-5b00-7d3f-84a4-d7f6d7411a59` (client_order_id `probe-v2-yes-1`) buy KXNBAGAME-26DEC29MIADAL-DAL x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa26-db78-7ac8-82d6-68c687e57406` (client_order_id `fix-atlsas-sizebreach-a7c00fbb`) sell KXNBAGAME-26DEC27ATLSAS-ATL x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa11-c508-7101-b298-18565be5fbbf` (client_order_id `s3b-d003e7b76cca631b0ee4`) sell KXHIGHDEN-26DEC25-T50 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa11-c120-7a0f-9261-8c39ac55ca98` (client_order_id `s3b-fd9feb222eb11b293ebd`) buy KXHIGHCHI-26DEC25-T35 x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa0c-fe60-72d7-b6c4-9c1aee76f34c` (client_order_id `89b1f68f-b296-cbed-50db-cf3f2e5b87d2`) buy KXNBAGAME-26DEC27MEMLAL-MEM x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa06-c4a0-706d-a676-43f7707e73d9` (client_order_id `ef4e0352-e5aa-4e28-9ac5-d89dc52f7a3e`) sell KXNFLGAME-26DEC25BUFDEN-DEN x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa06-c0b8-7690-a2eb-ec6957a2ae73` (client_order_id `b9cf9a41-c256-4399-b1c2-2fd10e1cd1f1`) sell KXNFLGAME-26DEC27TENLV-LV x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa06-c0b8-7335-b158-ea1abe1e0c3f` (client_order_id `f7dbf2a5-b33b-44ec-a07e-fa09032902dd`) sell KXNFLGAME-26DEC27JACDAL-DAL x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa06-b8e8-7ca8-ba80-15a56af07e86` (client_order_id `f8b5b81e-3c4b-4164-b5c4-492a75531a1e`) sell KXNFLGAME-27JAN03PITTEN-TEN x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa06-b8e8-7dde-9dd9-cd1689f02e64` (client_order_id `a7c04b57-d734-45b3-8461-0c983f6e1996`) sell KXNFLGAME-27JAN03DENNE-DEN x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa04-4fb8-73c7-a992-d744ceab8adf` (client_order_id `0cac1755-fadc-4385-8005-957e76946473`) buy KXNFLGAME-26DEC27LACMIA-MIA x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa04-4bd0-7c97-a4a3-2d75fa553463` (client_order_id `1f84431b-172b-4448-b99b-e3401a5fd481`) buy KXNFLGAME-26DEC26WASMIN-WAS x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa04-4bd0-7baa-b0bc-16c3818f0ee4` (client_order_id `0a0c1754-a0d9-4765-9864-be7a7f63f61f`) buy KXNFLGAME-27JAN02WASJAC-WAS x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa03-a3d8-7a29-8ce1-7af4f86af12c` (client_order_id `cf295055-854f-47b5-8665-ea7fa7667956`) buy KXNFLGAME-27JAN03SEACAR-CAR x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa03-9ff0-771e-a357-4843aa2a3a47` (client_order_id `8d3ce317-bf7e-4e45-96d5-a8f8710b14f2`) buy KXNFLGAME-27JAN03LARTB-TB x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa03-9ff0-7b71-b6b7-4d244090c471` (client_order_id `2264abc6-d525-4e09-b26a-a3a02c7d0f55`) buy KXNBAGAME-26DEC26INDUTA-UTA x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa03-9c08-729f-8f2d-15a328c56216` (client_order_id `381ea0e9-09ed-40f3-af32-85710435bc09`) buy KXNBAGAME-26DEC27PORDET-POR x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa00-4878-758d-9065-09de9445c5fd` (client_order_id `3bd7d4b1dae20376`) buy KXNBAGAME-26DEC27MEMLAL-MEM x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2aa00-4878-7451-8dea-7c829f09500c` (client_order_id `cd716d6c-c9c4-53f6-8e57-2c3f1036d9fd`) buy KXNBAGAME-26DEC28CLEBOS-BOS x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2a9fa-ce20-7935-9fee-3be5e7512b2f` (client_order_id `5b760740-7b3b-4410-94ba-46aab6719115`) buy KXNBAGAME-26DEC27INDDEN-DEN x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2a9f7-fb78-7ec3-8ddb-6007efec812a` (client_order_id `ce1528d2481f87f9c7998cf183487e7a`) sell KXNBAGAME-26DEC27MEMLAL-LAL x? @ ? — status=canceled, created ?, attributed runs: none
- order `01a2a9ea-a568-78bd-a9e3-010ccdff1519` (client_order_id `efd8a1b42297646cefe9dea4a077fe6b`) sell KXNBAGAME-26DEC27ATLSAS-SAS x? @ ? — status=canceled, created ?, attributed runs: none

## Recorded trades not returned by Kalshi queries

- db trade 1 (`sh-5e14d7c1bae11646714fbfae` / kalshi `01a2afcf-30e8-789f-b2f1-be0806be0863`) KXNBAGAME-26DEC25PHILAL-LAL status=closed
- db trade 2 (`sh-78ca707081117fa91fa9edb3` / kalshi `01a2afcf-30e8-7d64-9403-a2857c637592`) KXNBAGAME-26DEC25OKCMIN-OKC status=closed
- db trade 3 (`sh-0fd08e05026618ad6ffa1f96` / kalshi `01a2afcf-30e8-7550-a24e-027982ff1c8e`) KXNBAGAME-26DEC26PHXDAL-PHX status=resting
- db trade 4 (`sh-e687a5be1caee52bcd76577a` / kalshi `01a2afcf-30e8-76ab-90c1-b37d380d7f03`) KXNBAGAME-26DEC26MEMLAC-LAC status=resting
- db trade 5 (`sh-35beec44562110abff47efd0` / kalshi `01a2afcf-30e8-7bfc-8b08-1c29b31fa0c2`) KXNBAGAME-26DEC26CHAATL-CHA status=resting
- db trade 6 (`sh-19ed91a3972192bf1e23af77` / kalshi `01a2afcf-30e8-7cef-b25c-723c5dc9e442`) KXNBAGAME-26DEC27PHILAC-LAC status=resting
- db trade 7 (`sh-dcf7b31af62214c959ddb09c` / kalshi `01a2afcf-30e8-7e94-8007-39a9caa6a790`) KXNBAGAME-26DEC27CHAMIA-CHA status=resting
- db trade 8 (`sh-2918e4c046e838504fcdd474` / kalshi `01a2afcf-30e8-791f-957d-695e76ff02b6`) KXNBAGAME-26DEC27MILORL-MIL status=resting
- db trade 9 (`sh-ae4027725c9ac5930180364c` / kalshi `01a2afcf-30e8-73d9-bade-be3ef2181605`) KXNBAGAME-26DEC27OKCHOU-OKC status=resting
- db trade 10 (`sh-7bea3b1072f2eead5f02db10` / kalshi `01a2afcf-30e8-73b0-8d33-0147394c8039`) KXNBAGAME-26DEC28CLEBOS-CLE status=resting

## Verdict

**DISCREPANCY — 71 unrecorded order(s); re-dispatch of live mode stays blocked until persisted**
