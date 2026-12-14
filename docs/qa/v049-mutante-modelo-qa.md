---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-modelo-qa
commit: dff470f9f977d248858acd81d6e56e0647d72091
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1472, E1.2094)

- ci: dff470f9f977d248858acd81d6e56e0647d72091 verde

Comentário: `gh pr checks 1472` no head dff470f9: todos os checks exigidos passam (suíte 1/10 a 10/10, passos, pareceres, instalação, catraca e a conferência dela, teto de pulados, árvore já provada); os `skipping` são de push na develop. Pendente só `bateria (espera parecer)`, que espera este parecer (PARECER-LE-O-CI).

## Escopo e diff (1.ª rodada: tudo)
Diff `ae04ec12..dff470f9`, 2 arquivos, 12 linhas, nenhum código de produção:
- `tests/mutantes/v049-modelo-parecer-linha-ci.json`: ganha a segunda spec, que apaga a linha da prova do CI de `templates/projeto/docs/qa/_modelo.md`.
- `changelog.d/v049-mutante-modelo-qa.md`: fragmento, tipo Adicionado.

Pedido sem teste novo (o teste `ModelosLinhaDoCI` já existia); logo não há vermelho-antes-do-verde de teste novo a colar. A prova exigida é a de mutação, abaixo. Sem gatilho de segurança (`R-SEGURANCA`), sem UI, sem contrato de API: acessibilidade e E2E não se aplicam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Conferência 1: a nova spec morre pelo teste citado | `tests.test_modelos_parecer_avisos_2.ModelosLinhaDoCI.test_linha_do_ci_sozinha_e_comentario_na_linha_de_baixo`, mutante aplicado à mão | modelo de QA sem a linha da prova do CI (0 ocorrências onde se exige 1) | passou: com o mutante o teste falha, sem ele passa |
| Conferência 2: o trecho `de` da spec bate exatamente com o modelo de QA | contagem do trecho `\n- ci: <sha40> verde\n` em `templates/projeto/docs/qa/_modelo.md` (1 ocorrência) e `forge-mutante --conferir --base ae04ec12` | trecho ambíguo (0 ou 2 ocorrências faria a troca errar ou ser ambígua) | passou: 1 ocorrência, linha 29; `conferidas: o trecho de cada spec do diff no lugar` |
| Cobertura de guarda mudada sem mutante | `forge-mutante --cobertura --base ae04ec12` | guarda nova sem declaração | passou: só a linha `spec editada` do JSON; nenhuma condição Python mudada |
| Anti-duplicação (fragmento e spec) | `python3 -m unittest tests.test_forge.AntiDuplicacao`, sem `-I` | duplicata de registro | passou: Ran 2 tests, OK |
| Teste citado segue verde no head | `python3 -m unittest tests.test_modelos_parecer_avisos_2` | n/a | passou: Ran 6 tests, OK |

## Mutante à mão (a guarda do modelo de QA)
`bin/forge-mutante tests/mutantes/v049-modelo-parecer-linha-ci.json` recusou rodar duas vezes: o semáforo da máquina saiu 3 e a carga (load1/nproc 1.00) estava no teto ou acima ("Nada foi executado"; `forge-pesado status`: livre, fila 0, mas o semáforo não grava no sandbox). Sem veredito da ferramenta; por isso apliquei o mutante à mão, como o brief manda, com Python e `PYTHONDONTWRITEBYTECODE=1`, sem `sed -i` e sem `git checkout`:
- trecho `de` com 1 ocorrência no modelo (assert do script);
- controle no original: teste `OK`, rc 0;
- mutante (linha `- ci: <sha40> verde` apagada, resto igual): `AssertionError: 0 != 1 : templates/projeto/docs/qa/_modelo.md`, `FAILED (failures=1)`, rc 1: o mutante morre;
- restauração por gravação do conteúdo original: igual ao original (`True`); controle final `OK`; `git status` limpo.

Limite honesto: é prova à mão de uma só spec; a rodada da ferramenta sobre as duas specs fica sem veredito pela carga. `forge-mutante --conferir` (trecho no lugar) rodou e passou.

## Cenários e resultado real
- Equivalência do mutante: não é equivalente; o teste exige exatamente 1 linha `- ci: <sha40> verde` isolada por modelo, e o mutante deixa 0.
- Nota de leitura, sem achado: a fronteira "mais de uma linha" (2 ocorrências) não é coberta pela spec, mas o teste a barra pelo mesmo `assertEqual(…, 1)`; fora do escopo do pedido (um mutante por linha de guarda).
- Carga: sem janela de carga registrada; não é rodada de velocidade nem E2E.
