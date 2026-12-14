---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-tamanho-item-ponto
commit: 5054eb9f812efebe67920b5f10bc519ecd3e7cf4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 tamanho-item-ponto (PR 1476)

Etapa E1.2108, brief v049-qa-engineer-488, head 5054eb9f, base e6d2e21b. Primeira rodada, escopo completo, classe C (`R-QA`). Revisei o diff de `bin/forge_tamanho.py`, `tests/test_forge_tamanho.py`, `tests/mutantes/v049-tamanho-item-ponto.json` e o fragmento do changelog. Os pareceres de review e de segurança já estão aprovados no remoto; sobre o head 5054eb9f só há commits de parecer (dca3dea9), sem código.

- ci: 5054eb9f812efebe67920b5f10bc519ecd3e7cf4 verde

Check-runs do sha 5054eb9f (`gh api .../commits/5054eb9f/check-runs`): suíte partes 1 a 10 success, bateria (python 3.14), (passos), (pareceres) e (verificações longas) success, catraca (conferência) success, teto de pulados success, instalação success. Os de espera (`bateria (suíte verde, falta parecer)`, `catraca (conferência verde, falta rótulo)`) também saíram success.

## Achados
- A1 (recomendado) tests/test_forge_tamanho.py:643 · `..` e `bin/..` viram `.` e `bin/.` na recusa e nenhum teste os cobre (a recusa em si está certa; o A1 do review já aponta o nome na mensagem). Cobrir os dois no subTest de pasta se o nome for mantido.

## Critério → teste → resultado
O pedido não traz `CA-n`; as obrigações vêm do cartão E1.2104 (item `.` e `bin/.` ficam e são recusados como pasta; o ponto de frase sai).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `.` numa linha com outro arquivo é recusado como pasta | `PartesEmComum.test_glob_ou_pasta_recusa_sem_comparar` | item igual só à raiz | passou (HEAD), cai na base |
| `bin/.` recusado com esse nome | o mesmo teste e `test_ponto_de_frase_sai_e_o_ponto_que_e_pasta_fica` | último pedaço é ponto | passou, cai na base |
| ponto de frase depois de letra ou crase sai (`bin/x.py.`, `` `bin/x.py`. ``) | `test_ponto_de_frase_sai_e_o_ponto_que_e_pasta_fica` | ponto depois de nome de arquivo | passou, cai na base |
| crase com ponto (`` `bin/.`. ``, `` `skills/`. ``) | o mesmo teste | pontuação depois da crase | passou, cai na base |
| a recusa de pasta e glob anterior segue | `test_glob_ou_pasta_recusa_sem_comparar` (itens antigos), `PartesPontoSemRecusa` (A1 a A5) | glob, `./`, `skills/` | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho e6d2e21bc0882e01f5aa650988db98c925ddbe9f --modulos test_forge_tamanho` (rodado no head dca3dea9, que só soma os dois pareceres; o código é o do 5054eb9f):

```
vermelho: base=e6d2e21bc088 head=dca3dea987d8 módulos=test_forge_tamanho (restrito por --modulos)
tests.test_forge_tamanho.PartesEmComum.test_glob_ou_pasta_recusa_sem_comparar · H=ok · B=falha · prova (asserção)
tests.test_forge_tamanho.PartesEmComum.test_ponto_de_frase_sai_e_o_ponto_que_e_pasta_fica · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=72; prova (asserção)=2
```
Os dois testes novos ou mudados caem na base e passam no head; nenhum cai no head.

## Mutantes
`bin/forge-mutante tests/mutantes/v049-tamanho-item-ponto.json` (rev=dca3dea987d8, código igual ao do 5054eb9f):

```
IP1 · morreu · bin/forge_tamanho.py:208
IP2 · morreu · bin/forge_tamanho.py:208
IP3 · morreu · bin/forge_tamanho.py:208
IP4 · morreu · bin/forge_tamanho.py:208
```
Conferência da lista contra o diff: a única linha de guarda nova é a 208 (a condição de `sem_pontuacao_do_fim`); os quatro mutantes a cobrem (volta ao antigo, só o `.`, pontuação que não é ponto, só a raiz). Nenhuma guarda sem mutante, nenhum sobrevivente.

## Bordas rodadas à mão
Sonda em `itens_da_linha` e `chave_do_item` (Python, `PYTHONDONTWRITEBYTECODE=1`): `.` dá `['.']` e recusado; `bin/.` dá `['bin/.']` e recusado; `..` dá `['.']` e recusado; `bin/x.py.` dá `['bin/x.py']` e aceito; `` `bin/.`. `` dá `['bin/.']` e recusado; `` `bin/x.py`. `` dá `['bin/x.py']`; `bin/;` dá `['bin/']` e recusado; `bin/.;` dá `['bin/.']`; `bin/./` e `./.` ficam e são recusados. Ponta a ponta, `bin/z.py ..` e `bin/z.py .` dão `partes: P5: ... é glob, pasta, absoluto ou tem ..` (falha fechada). A confirmação da conferência de duplicação: `python3 -m unittest tests.test_forge.AntiDuplicacao`, 2 testes, OK.

## Parecer
Aprovado. A obrigação do cartão está coberta e provada: os testes caem na base, os quatro mutantes morrem e as bordas pedidas (`.`, `bin/.`, `..`, `bin/x.py.`, crase com ponto) recusam ou aceitam como esperado. Sem bug aberto. A suíte inteira roda só no CI do PR, citado acima, e o parecer não a reexecutou (`R-QA`).
