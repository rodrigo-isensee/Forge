---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-ci-falha-com-motivo
commit: 64f4efe2337257411d31980cda96e7f256219500
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-24
---
# QA: v052, motivo da falha do CI em anotação (E900.80, PR 1734)

**Afrouxamento real: não.** Os três passos que ganharam `tee` devolvem o mesmo código do comando direto, o passo novo da catraca não reprova nem aprova nada e o da mutação só roda na falha. Nenhum check, teste, permissão ou condição de bloqueio saiu ou ficou mais brando.

- ci: 64f4efe2337257411d31980cda96e7f256219500 verde

Fora ficaram `bateria` e `bateria (pareceres)`, pelos pareceres anteriores. No head `bd7fc8ca8` (só pareceres depois do código) tudo concluiu verde, fora os dois que esperam parecer ou rótulo.

## Achados
- A1 (recomendado) .github/workflows/catraca.yml:72 · passo que reprova depois da catraca (check anterior verde ou em andamento, ou API sem resposta, :71) anota só a regra que espera o rótulo, como erro; o motivo (`vermelho para ele não valer`) fica no registro. Reproduzido com o passo real e `gh` de mentira.
- A2 (recomendado) scripts/anotar-motivo.py:36 · a leitura da spec não trata RecursionError: spec muito aninhada encerra o anotador com 1 e sem anotação; o passo já está vermelho. Reproduzido.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Falha de teste diz qual e por quê | CT-01 | várias falhas e traceback | passou |
| Falha de mutante diz qual e por quê | CT-02, CT-03 | quatro classes, recusa do executor | passou (linhas de mutante montadas, ver abaixo) |
| Falha da catraca diz qual regra e por quê | CT-04, CT-05 | várias regras, queda, espera | passou, com A1 |
| Só espera do rótulo não vira erro | CT-05 | espera real (rc 3) | passou |
| Registro vazio ainda diz algo | CT-06 | vazio | passou |
| Passo verde não anota erro | CT-07 | liberada pelo rótulo, registro vazio | passou |
| Código de saída não muda | CT-08 | rc 0, 1, 2 e registro não gravável | passou |

## Cenários e resultado real
Cópia de brinquedo da árvore do head, ferramentas de verdade, blocos `run:` lidos dos workflows.

- **CT-01, teste** (`falhas-no-resumo.py`, que o PR não muda), três anotações: `...F.test_queda: KeyError: 'motivo-real'`, `...F.test_outra: AssertionError: 'a' not found in 'bbb'`, `...F.test_soma: AssertionError: 2 != 3`.
- **CT-02, recusas reais do `forge-mutante`** (rc 2 direto e no passo): spec inválida sai com `spec inválida; nada foi executado` e a chave que falta; recusa por carga sai com o texto do semáforo e o motivo (CPU, memória).
- **CT-03, mutante vivo:** **não cumprido com registro real**: a rodada local foi recusada por carga da máquina em todas as tentativas. Com as linhas montadas no formato do executor, saem quatro erros (`sobreviveu`, `inválido`, `sem veredito`, `controle vermelho`), cada um com mutante, guarda, spec, arquivo e motivo; `morreu` não sai.
- **CT-04, catraca com várias falhas** (teste apagado, arquivo protegido, PR sem seções): rc 1 direto e no passo; seis erros, um por regra com o porquê, e um aviso `catraca só espera o rótulo` para o arquivo protegido.
- **CT-04b, queda:** com a catraca quebrada de propósito, uma anotação de erro por passo, terminando em `KeyError: 'motivo-real-da-queda'`; rc 1 igual ao direto.
- **CT-05, espera do rótulo:** saída real da catraca (rc 3); o passo sai 0 e há só o aviso. Com o check anterior `success` ou `in_progress`, ou a API sem resposta, o passo sai 1 (A1).
- **CT-06, registro vazio:** `o passo reprovou sem linha de motivo no registro`.
- **CT-07, verde:** nenhuma anotação.
- **CT-08, rc:** igual ao do comando em todos os cenários acima; os testes `Passos` cobrem 0, 1 e 2 e o registro não gravável.

No próprio PR a anotação da catraca ainda não roda: o anotador não está na base. A prova dela é local.

## Vermelho antes do verde
`bin/forge-testes --vermelho f0b87856069fbf765be7f24a9dd11b2c6e94dcf1 --modulos test_ci_falha_com_motivo`, rc 0:

```
vermelho: base=f0b87856069f head=bd7fc8ca80ff módulos=test_ci_falha_com_motivo (restrito por --modulos)
contagem: prova (API ausente)=2; prova (asserção)=2; prova (exceção)=19
```

Os 23 testes passam no head.

## Mutação
Pelo CI (ordem do brief), no `bd7fc8ca8`, as cinco pernas `mutação (specs do diff)` com `success`: jobs 159655823672 (`v052-ci-falha-com-motivo.json`), 159655823593 (`-2`), 159655823580 (`-3`), 159655823634 (`-4`) e 159655823757 (`-5`).

`bin/forge-mutante --cobertura --base f0b87856069fbf765be7f24a9dd11b2c6e94dcf1`: rc 0, toda linha de guarda listada sai `coberta`.

## Prova não cumprida
`forge-check pr v052 --previo`: não cumprido, por ordem.
