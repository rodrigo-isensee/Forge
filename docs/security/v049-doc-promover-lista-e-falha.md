---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-doc-promover-lista-e-falha
commit: 3a14495b6ed0308d5c07ee62e012830565794977
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1474, lista inteira e aviso de falha da leitura no guia da promoção, E1.2100)

- ci: 3a14495b6ed0308d5c07ee62e012830565794977 verde

## Gatilhos
Gatilhos: controle do Forge (texto do guia sobre a lista que a catraca protege e o aviso do `--promover --dry-run`, R-CONFORMIDADE; nenhum arquivo de controle mudado).

## Escopo lido
1.ª rodada. Diff `ae04ec12..3a14495b` (2 commits): `docs/fechamento-integrador.md:108` (item "Promoção pela marca"), `tests/test_docs_metodo_merge.py:8` e `:39-48`, `tests/mutantes/v049-doc-promover-lista-e-falha.json` (novo), `tests/mutantes/v049-doc-aviso-promover-dryrun.json` (trecho realinhado ao texto novo) e o fragmento `changelog.d/`. `bin/`, `scripts/`, `hooks/`, `tests/catraca.py` e `tests/config.json` sem mudança. Os commits acima do `commit:` (a650e18b, bbc87688) só somam os pareceres de review e QA. Relidos `avisar_controle` (bin/forge-fechar:2146-2164), a chamada no ramo `--promover --dry-run` (bin/forge-fechar:2199-2201) e `PROTEGIDOS` (tests/catraca.py:48-52).

## Conclusão
O texto novo descreve o controle real com fidelidade e não afrouxa nada.
- Lista inteira: o script filtra cada caminho do diff por `a.startswith(c.PROTEGIDOS)` (bin/forge-fechar:2159), a tupla inteira da catraca carregada pelo blob conferido (`blob_catraca`, bin/forge-fechar:524 e 2151-2153), sem cópia no script. A doc antiga, que citava só `tests/catraca.py`, subdizia a cobertura; a nova diz a `PROTEGIDOS` inteira, e o teste proíbe a frase antiga por `assertNotIn`.
- Falha da leitura: código não zero do diff ou exceção do carregamento levam ao aviso de bin/forge-fechar:2161; a frase citada na doc é prefixo literal dele, e o teste confere a mensagem no script (`aviso: <frase>`), o que amarra doc e código em vez de só o nome da função.
- Código de saída: os dois avisos não alteram a saída; o `if/elif` sem ramo verdadeiro devolve 0 sob `set -euo pipefail` (bin/forge-fechar:134) e o ramo termina em `exit 0` (bin/forge-fechar:2201). "Nenhum dos dois avisos muda o código de saída" bate.
- Contorno: o texto não traz comando de rótulo nem sugere que o aviso, ou a falta dele, dispense a catraca do PR de promoção, que segue sendo o portão no servidor. A falha da leitura é dita como aviso, não como passe.
- Teste e mutantes: `tests.test_docs_metodo_merge` passa aqui (4 testes OK). O `forge-mutante` recusou pela carga da máquina, sem executar; apliquei à mão cada troca das duas specs (as três de `v049-doc-promover-lista-e-falha.json` e a realinhada de `v049-doc-aviso-promover-dryrun.json`) numa cópia em pasta temporária: o teste do item passa na base e falha nas 4 trocas.

## Detalhe dos achados
Sem achado de segurança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff e do script; o scanner de segredos não está no PATH (lacuna registrada; o diff não tem forma de chave, lido à mão). Suíte inteira pelo CI do head revisado (runs CI, Catraca e Obsoletas em `success` no 3a14495b).
