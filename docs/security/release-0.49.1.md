---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.1
branch: melhoria/v049-marca-0491
commit: 2237d0f5dbc63cedcf72d544a8c9a30d70771f45
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: release-0.49.1 (PR 1271, marca da 0.49.1 e leva contra a main, E2.4)

Escopo: `92d4ab02..2237d0f5`, do merge-base com a main até o Revisar-sha: 222 commits, 182 arquivos, 23 PRs juntados e a marca. A main só andou pela promoção da 0.49.0, com a árvore igual à do merge-base (`git diff 92d4ab02 origin/main` vazio). Depois do Revisar-sha, a branch só recebeu os pareceres de QA (2e4763b3) e de devops (d807f357), ambos em docs/. Nada disso cai no domínio de segurança.

Gatilhos: controles do Forge (hooks conformidade, recibo e medir-maquina, .githooks/pre-push, catraca pr-texto e guarda de mutante, workflow ci.yml, forge-check classe, entrega e selar, forge-fechar 2b, forge-copia, preparar-estacao isolamento), entrada livre citada na recusa do hook.

## Resumo
Aprovado. Cada um dos 23 PRs tem os três pareceres (segurança, review e QA) `aprovado` em docs/<pasta>/<branch>.md. Em todos, o `commit:` do parecer de segurança é o código final do autor. Um script conferiu as diferenças entre o `commit:` e o head mesclado (`^2`), restritas aos arquivos do próprio PR. Nos casos com diferença, o que entrou depois foi:
- código de outros PRs trazido pela junção da develop (1226, 1258, 1260, 1262, 1264, 1255);
- no 1220, testes e spec de mutante (292aff30, revisados por review e QA nesse head), sem hooks/.
Na junção do 1255 (d0f021ee e 9ab70e65), o `--remerge-diff` mostra conflito resolvido só em `tests/apoio_volta_unica.py` (MEDIDA_DO_CORPUS) e em `tests/provas/v0479-corpus-custo.md`. Nenhum trecho de controle mudou ali.

A marca (3275957f e 2237d0f5) só toca a versão (0.49.0 → 0.49.1, nos dois plugin.json), o CHANGELOG e os 23 fragmentos que ela apaga. A junção 5ff8e45d não tem resolução de conflito. Fora esses arquivos, `git diff origin/develop HEAD` é vazio (develop em b190a739).

## As 12 regras afrouxadas (PRs com o rótulo do dono)
A leva não muda docs/regras/ nem tests/config.json. Os 12 PRs levam o rótulo por tocarem arquivo protegido da catraca, e nenhum abre furo explorável:
- 1209 (bin/forge-check:1284 e :1294): no Forge, fora da promoção, `pareceres_exigidos` soma os três da catraca. Só acrescenta exigência, nunca tira. Aperta.
- 1218 (.githooks/pre-push:676): a saída 3 do plano dirigido vira `exit 3` sem anotar prova. O envio segue barrado (saída diferente de 0). Neutro.
- 1220 (hooks/_comum.py:2798 e :2909): a linha do erros.log do prazo vencido ganha carga, núcleos, CPU e passo, lidos sob o vigia do registro. A decisão não muda (a recusa do `prazo_vencido` fica igual). Neutro.
- 1259 (tests/catraca.py:1138): o PROTEGIDO de tests/ entra na guarda de mutante. Aperta.
- 1262 e 1267 (bin/forge-check:3930 a :3970 e a conta do Desde): o portão responde pelo que vem depois do Revisar-sha X.
  - X vem só de brief selado e só nas etapas de parecer, nunca na de código.
  - Código depois de X segue no escopo.
  - O parecer conta como sobre o código quando: o `commit:` é sha (COMMIT); só há commits de parecer, sem merge, entre X e cada mudança dele; e, antes de X, ele só mudou em commit só da pasta do tipo.
  - O papel autor da volta só vale trazido.
  - O git que falha não isenta.
  Afrouxa só a contagem do intervalo, com o motivo nos itens E1.568 e E1.632.
- 1263 (tests/catraca.py:2271): o pr-texto reprova `Rótulo: sem afrouxamento` com arquivo protegido e sem o rótulo. Evento ilegível conta como nenhum rótulo (falha fechada). Aperta.
- 1265 (bin/forge-copia:55 e :448): o clone nasce com `gc.auto=0` e `maintenance.auto=false`. Muda só a manutenção do git local, sem efeito em controle. Neutro.
- 1256 (hooks/_comum.py:2606 a :2630, hooks/conformidade.py): a recusa cita o trecho.
  - O trecho sai mascarado, sem controle, com crase trocada e até 50 caracteres, depois do `Corrigir:`.
  - Toda recusa continua recusa.
  - Fica aberto o custo de tempo da A1 abaixo.
- 1253 (.github/workflows/ci.yml:586 e :595): a CLI fica fixada em 2.1.337. O `--strict` aceita só o aviso exato de bin/ quando: há um aviso só, nenhum erro, saída 1 e a última linha é a esperada. Qualquer outro aviso reprova (S1 do parecer do item). Afrouxa de forma estreita, com o motivo (ADR 0001).
- 1264 (bin/forge_apoio_testes.py:29): a folga do cgroup passa a ser anon + shmem + kernel − slab recuperável. Campo forjado ou ausente cai na conta antiga. Mede recurso, sem efeito em controle. Neutro.
- 1255 (bin/forge-check, selar): o selar recusa a prova com PR que não é o da branch e o caminho inexistente no Entregar. A Branch crua não chega mais ao gh (A1 da rodada do item, fechado). Aperta.

Fora do rótulo, hooks/recibo.py (1219) e hooks/medir-maquina.py (1261) mudam por trecho do dono, com isenção confirmada no pedido v049 e parecer de segurança aprovado em cada item. O recibo passa a abrir o turno depois da fala final do assistente seguida de registro da conversa, e o medir-maquina passa a escrever uma linha só com data futura. Nenhum dos dois deixa de recusar o que recusava. scripts/preparar-estacao.sh (1260) recusa FORGE_MONTAGENS de fora na prova do isolamento. Aperta.

## Recomendados abertos nos itens (já em cartão ou ideia, não seguram)
Todos têm `não explorável:` no parecer do item ou ganham essa marca aqui (A1). Estão em docs/kanban/ideias.md:
- 1263 A2/A3: grafias que escapam e regex quadrática (linha 1314).
- 1254 A1: `patch-id --stable` (linha 1254).
- 1268 A1/A2: zero à esquerda lido em octal (linha 1352).
- 1255 A3/A4: `Branch: 9` e `-R` sem conferir o repositório (linhas 1322 e 1323).
- 1261 A1: relógio lido antes da trava, que só duplica uma linha de medida. É vizinho do I-291.

## Achados
- A1 (recomendado) hooks/_comum.py:2615 · não explorável: o A1 do 1256 entrou sem a marca nem volta (ideia na linha 1331). A citação lê o comando inteiro (1 MB 0,33 s, 4 MB 1,32 s, sonda local). Só come a folga de 1,5 s acima de ~4 MB, maior que a saída de uma chamada do modelo. Vira cartão (dono, hooks/).

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: 2237d0f5dbc63cedcf72d544a8c9a30d70771f45 verde via 2237d0f5dbc63cedcf72d544a8c9a30d70771f45

CI do Revisar-sha 2237d0f5:
- run 47590620822: suíte 10/10, bateria (python 3.14, passos, pareceres, verificações longas, suíte verde), instalação e teto de pulados em success; os jobs de push na develop, skipped.
- runs 47590620830 e 47590671049: catraca em success.

O run 47592637783 está pendente no head d807f357, aberto pelos pareceres de QA e devops. Não toca o domínio.

Ferramentas no PATH: só o shellcheck, que o CI já roda. Faltam gitleaks, osv-scanner, zizmor, actionlint e semgrep: é lacuna registrada, e nada foi instalado (R-CUSTO). A leva não traz credencial. O que rodou aqui:
- leitura dos diffs por PR (`^1..merge`);
- o script de âncora de cada parecer (`commit:` contra `^2`);
- `--remerge-diff` das junções;
- a sonda de tempo da `citacao`.
Por ordem do brief, nenhuma suíte nem mutante.
