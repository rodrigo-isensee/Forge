---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-fala-com-caminho
commit: 6d02e10ca3cfe9968176e1b87499ffda546dba40
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 decisao-fala-com-caminho (PR 1566, E1.2593)

- ci: 6d02e10ca3cfe9968176e1b87499ffda546dba40 verde via e8af918e63e109ad228a5ad6a51759b4bea303ca

Escopo: o diff contra a base 4e6ad767 muda `bin/forge-check` (constante `FALA_CITADA` e um ramo em `decisoes_cobradas`), `tests/test_forge.py`, a spec de mutantes e o fragmento de changelog. Depois de 6d02e10c só entraram os pareceres de review (e8af918e) e de segurança (9f31e3b0), só em docs/reviews e docs/security. O CI de e8af918e está verde; o de 9f31e3b0 só falha em `bateria` e `bateria (pareceres)`, que esperam este parecer.

## Achados
- A1 (bloqueante) bin/forge-check:9426 · FALA_CITADA usa `\d`, que casa dígito Unicode: reproduzido, `re.fullmatch` aceita `fala-` com dígitos de largura total, nome que o gravador nunca escreve, e a recusa de registro ausente (que a base fazia) afrouxa. Trocar por `[0-9]` e somar o caso ao teste da recusa e à spec de mutantes.

## Motivo
Reprovo pelo requisito do brief "sem afrouxar a recusa", o mesmo defeito do achado A1 do parecer de segurança; o bug está em `docs/qa/bugs/v049-fala-citada-digito-unicode.md`. Nenhuma sonda do plano antecipado cobria dígito não ASCII: lacuna do meu plano, achada pela leitura da regex depois do review de segurança.

## Critério → teste → resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Fala citada pelo caminho (com e sem `~/.forge-contrib/`) é informativa e não reprova | `test_fala_citada_pelo_caminho_nao_reprova` | as duas formas do prefixo; rc 0 e a linha `decisões: fala citada ...` | passou; vermelho na base |
| A forma gravada por `pedido fala --gravar` passa na conferência | `test_citacao_que_o_gravador_imprime_passa_na_conferencia` | usa o caminho real que o gravador imprime, não um literal | passou; vermelho na base |
| A recusa de registro ausente não afrouxa | `test_fala_fora_do_nome_do_gravador_reprova` | `fala-1.md`, `nota-...md`, pasta `..` (travessia); falta dígito não ASCII | passou, mas não cobre dígito Unicode (A1); verde na base, como deve (guarda) |

## Cenários e resultado real
- **Brief diz 4 testes novos; o diff traz 3** (`git diff 4e6ad767..HEAD -- tests/test_forge.py | grep -c '^+    def test_'` = 3). Os 3 cobrem as asserções pedidas; a diferença é de contagem no texto do brief, não de cobertura.
- `python3 -m unittest tests.test_forge.DecisoesCobradas`: 33 testes OK no head. `python3 -m unittest tests.test_forge.AntiDuplicacao`: 2 testes OK.
- **Vermelho antes do verde.** `bin/forge-testes --vermelho 4e6ad767cd648776a5fee1500cc13daaeada4adb --modulos test_forge` saiu "sem veredito" (prazo de 600 s por cópia: o módulo inteiro é grande demais); não vale como vermelho. Refeito à mão numa cópia descartável do head em $TMPDIR com só `bin/forge-check` voltado ao da base: falham `test_fala_citada_pelo_caminho_nao_reprova` (as duas formas, "1 != 0", saída `decisões: registro citado ausente ".../fala-20261216-135200-00.md"`) e `test_citacao_que_o_gravador_imprime_passa_na_conferencia`; `test_fala_fora_do_nome_do_gravador_reprova` passa na base, esperado (prova que a recusa continua). Classe inteira na base: "FAILED (failures=3)" (2 testes, 3 subtestes); no head, OK.
- **Os 4 mutantes da spec**: `bin/forge-mutante tests/mutantes/v049-decisao-fala-com-caminho.json --processos 4`, rodado uma vez antes de a carga subir: 4 linhas `morreu`: `bin/forge-check:10193` (ramo da fala), `bin/forge-check:10194` (severidade informativa) e `bin/forge-check:9426` duas vezes (as duas faixas da regex). As tentativas seguintes saíram rc=2 "a máquina está acima do teto: load1/nproc 1.00" (nada executado, sem veredito). Confirmação pelo CI do PR: `mutação (specs do diff) (tests/mutantes/v049-decisao-fala-com-caminho.json)` pass e `mutação (lista das specs)` pass.
- **Cobertura da lista contra o diff**: `bin/forge-mutante --cobertura --base 4e6ad767cd648776a5fee1500cc13daaeada4adb` → `coberta · bin/forge-check:10193 · ... · declarado, não provado` (a única condição Python mudada tem mutante); a severidade e as duas faixas da regex têm mutante próprio.
- Leitura do código contra o abuso: `re.fullmatch` ancora o caminho inteiro; `(?!\.+/)` recusa a pasta só de pontos; a fala não é lida (não vira fonte de decisões). Falha: o `\d` do padrão (A1).
- Sem teste pulado; sem banco nem navegador; sem janela de carga (não é velocidade nem E2E).
