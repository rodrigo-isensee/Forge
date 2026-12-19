# Ataques antes do código: G2-PARECER-COMO-STATUS, cortes V0, R12a, R12b e R11

Pedido v049, etapa E1.2681. Desenho: `staging/arq-g2-parecer-status/desenho.md` (E1.2679), seções 3, 4 e 5. Base lida: `develop` 1e30b979. Complementa `docs/security/ameacas/g2-parecer-status.md`: os IDs M1.x a M20.x e T4 são de lá e valem como estão. Revisão estática; sondas só no scratchpad, com `gh` falso, sem rede.
Gatilhos: controles-do-forge (`tests/catraca.py`, `bin/forge_pareceres.py`, `bin/forge-check`), autorizacao (quem faz contar um parecer aprovado), ci-cd (job `bateria (pareceres)`).

**Pergunta fixa do desenho.** Quem pode gravar ou fazer contar um status aprovado, e por qual caminho?
- Status: só quem tem escrita no repositório. Conta só o da dona, com `creator.login` igual ao dono do `BASE_REPO` (`tests/catraca.py:2471`, M1.1, M1.2). O `GITHUB_TOKEN` de workflow grava como `github-actions[bot]` e fica fora. Um token da dona num segredo de workflow é barrado pela regra `segredo-do-workflow` (`tests/catraca.py:60`, M1.3).
- Comentário: qualquer conta do GitHub, porque o repositório é público. Conta só o da dona, com `html_url` igual ao `target_url` do status (`tests/catraca.py:2481-2483`).
- Lacuna de sempre (T4, [B]): toda sessão de agente é a dona. Este documento não a fecha. Ele mede o que os cortes mudam nela.

## 1. V0 (Emenda V): manter o job lendo a publicação deixa algum caso que o R14 original fecharia?

**Resposta: não.** O R14 original tirava o job e dependia do ruleset com o agregado `pareceres`. Esse agregado é um status único gravado pela dona (`bin/forge_pareceres.py:409-430`). Um `gh api` cru da dona com `pareceres` `success` passaria no ruleset sem comentário nem sha256. O V0 exige mais: status por tipo, comentário da dona no PR, sha256 da descrição igual ao do corpo e frontmatter igual à origem (`tests/catraca.py:2457-2496`). Todo caso que o R14 fecharia, o V0 também fecha. O V0 não afrouxa a ADR 0008 (`afrouxa: não`, pelo critério do desenho). Condição: os pontos A1 a A3 da seção 2 entram no R12a e no R12b.

**Caso do desenho: status cru da dona (M4.2, T4) aceito pelo CI.** É o mesmo caso da Emenda CA.
- No CI, o `--publicacoes` não tem o registro M4.1, então o CI aceita o status cru. É limite conhecido (ADR 0019, CA, "Limites").
- Na leitura local, o `forge-check pr` com status (`pr_da_cli` → `cmd_pr(..., pelo_status=True)`, `bin/forge-check:1878`, `:1896`) chama `vigentes` → `conferido`. Esse caminho recusa o status sem a linha do registro (`bin/forge_pareceres.py:221`). O status cru com comentário novo não tem essa linha, então fica de fora. O passo 1 do `forge-fechar` roda esse `pr`.
- **Uma exceção, provada pela sonda S1 (achado A1):** o status antigo regravado igual. Ele repete a descrição e o `target_url` de uma publicação legítima. A linha do registro dessa publicação já existe, porque o registro guarda (sha, contexto, sha256, comentário) e não o id do status. Por isso a regravação passa no CI e também na leitura local. Ela vira o status mais novo e esconde um `reprovado` posterior do mesmo papel. Fora do `publicar`, o POST só sai por um caminho que o hook não modela (interpretador ou `curl`: o aviso M4.2 está aberto, `g2-parecer-status.md`, seção 10). É a mesma via do T4, mas com um alcance que o T4 não tinha: a defesa local também cai.
- Merge fora do `forge-fechar`: no clone do Forge, o `gh pr merge` passa pelo hook `parecer` com `ATALHO` (`hooks/parecer.py:906`, `:157`). O `gh api` de merge é crítico (`hooks/parecer.py:452`). O botão do GitHub é do usuário.

## 2. R12a e R12b: ataques, mitigação e teste

Formato de cada linha: entrada · caminho · resultado esperado · teste (nome proposto ao `tech-lead`, em `tests/test_catraca_autoria.py`, salvo onde diz outro). "R12a" é a função pura `documentos_publicados` e "R12b" é a fiação em `_pareceres_do_arquivo` (`tests/catraca.py:2590`).

### 2.1 Achados que mudam o desenho (bloqueantes do corte, se o código entrar sem eles)

- **A1 · alta · regravação do status antigo (sonda S1).** Evidências: `tests/catraca.py:2477` (escolhe o mais novo, `dela[-1]`) e `bin/forge_pareceres.py:221` (o registro não tem o id do status).
  - Caminho de ataque: uma sessão com o token da dona regrava, por POST cru, o status `success` antigo de um papel (mesma descrição, mesmo `target_url`) depois do `failure` desse papel no mesmo commit, ou num commit de domínio igual. O `reprovado` some no CI e no `forge-check pr`.
  - Correção mínima nos dois leitores, com a mesma regra (paridade): cada comentário vale para um status só. Mais de um status da dona do mesmo contexto apontando para o mesmo id de comentário → `diverge` no R12a e `None` no `conferido`. O `publicar` sempre cria um comentário novo (`bin/forge_pareceres.py:413`), e nenhum fluxo legítimo copia status (não há `herdar` em 1e30b979), então a regra não quebra fluxo.
  - Reforço local, opcional: o registro M4.1 guarda o `id` devolvido pelo POST do status, e o `conferido` exige o `id`.
  - Dono: `tech-lead` (R12a). O cartão do `vigentes` vai para o dono de `bin/forge_pareceres.py` (grupo do R13).
  - Teste: `test_r12_status_regravado_apos_reprovado_nao_vale` (R12a) e `test_c0_status_regravado_apos_reprovado_nao_vale` (`tests/test_forge_pareceres.py`, `vigentes`). Entrada: a da S1. Espera: `diverge` e `None`.
- **A2 · alta · paridade por construção, não por amostra.** O desenho propõe um "documento virtual" que passa pelo `cmd_pr` de arquivo. Esse caminho difere do `publicado_no_pr` (`bin/forge-check:2469`) em quatro pontos, cada um com um veredito diferente para o mesmo texto:
  - (a) o `campos` do status leva `parecer` e `commit` do conferido (`:2486`, M8.1), e o do arquivo leva os do texto;
  - (b) a `rodada_anterior` (`bin/forge_pareceres.py:328`) alimenta o G1.2 (`fora_do_delta`). Sem ela no CI, um bloqueante novo fora do delta passa no CI e reprova no local. Esse é o caso de reversão da seção 3 do desenho;
  - (c) o arquivo passa por `validar_documento`, com a violação de chave repetida (sonda S2), e o status passa por `ler_frontmatter`, sem ela;
  - (d) as guardas que só existem no arquivo (`dos_conferidos` por blob, T-1 e `parecer_commitado`, `bin/forge-check:2362-2410`) não podem morder um documento virtual.

  Correção mínima: o R12b monta, a partir do JSON, a mesma tupla `publicados` que o `pareceres_publicados` devolve (`(False, {tipo: (veredito, url, origem, sha256, corpo, anterior)})`) e chama o próprio `cmd_pr(..., pelo_status=True)`, com a leitura injetada no lugar do `vigentes`. Ficam de fora só as exclusões declaradas: o registro M4.1 e o M9.3 (`status_do_conferido`, `:2495`, que lê o pedido na pasta de controle, ausente no CI). A paridade passa a ser "mesma função, mesmo texto". Se o arquiteto mantiver o documento virtual, o teste de paridade cobre (a) a (d) e cada exclusão, um a um. Dono: `tech-lead`. Teste: `test_r12_paridade_com_cmd_pr`, parametrizado sobre o corpus da seção 4 mais os casos C1 a C14. Para cada um, o veredito do job (rc 0 ou 1) é igual ao do `cmd_pr(pelo_status=True)` com `vigentes` falso que devolve o mesmo corpo, salvo as linhas marcadas `exclusao: M4.1|M9.3`. Nenhuma linha pode ter o CI aprovando e o local reprovando por texto.
- **A3 · média · a lista lida pelo CI.** Evidência: `bin/forge_pareceres.py:377-389`. A `lista_fechada` lê o `ls-remote`, cai no `refs/remotes/origin/develop` sem rede e nunca lê o commit da base do run. Se o R12b a reusar no CI, o veredito depende da rede e da hora, não da base do merge.
  - Correção mínima: o R12b lê a lista com `git cat-file blob <BASE>:.github/pareceres-lista-fechada.json`, onde `<BASE>` é o `HEAD^1` do checkout (`.github/workflows/ci.yml:737`). Nunca o `HEAD_SHA` nem o `HEAD`. A forma é a mesma da `lista_fechada`: lista JSON de `int`, sem `bool`. Forma errada levanta (rc 1).
  - Ausente na base: nada muda. Presente no head e ausente na base: ignorada.
  - Teste: `test_r12_lista_no_head_ignorada`, `test_r12_lista_da_base_fora_da_forma_reprova` e `test_r12_nao_chama_ls_remote` (um `git` falso que falha no `ls-remote`).

### 2.2 Casos de abuso do R12a e do R12b (o `qa-engineer` os escreve; todos passam a valer antes do merge do R12b)

| # | Entrada | Caminho | Esperado | Teste |
|---|---|---|---|---|
| C1 | Comentário da dona editado depois do status (corpo com outro sha256) | JSON → `documentos_publicados` | `diverge`; o tipo não aprova; rc 1, nunca espera | `test_r12_comentario_editado_nao_vale` |
| C2 | O mesmo, com um status anterior bom no mesmo contexto | idem | não volta ao anterior (C0-1); rc 1 | `test_r12_mais_novo_quebrado_nao_volta_ao_anterior` |
| C3 | Comentário apagado (o id do `target_url` fora da lista) | idem | `diverge`, sem voltar ao anterior | `test_r12_comentario_sumido_nao_volta` |
| C4 | `target_url` de comentário de outro PR do mesmo repositório, ou de outro repositório, com corpo igual | idem | `diverge` (`int(u[4]) != pr` e `html_url`) | `test_r12_outra_conta_ou_outro_pr_fora` |
| C5 | Comentário com o corpo certo, mas de outra conta (colaborador, conta do fork, `github-actions[bot]`) | idem | não conta (filtro pela conta antes do mais novo, M1.2) | idem |
| C6 | Status `success` da dona num commit da base, ou de outra branch, fora de `commits` | idem | não entra na escolha; sem outro: espera (rc 3) | `test_r12_status_fora_do_pr_ignorado` |
| C7 | PR de fork (`HEAD_REPO` diferente de `BASE_REPO`) com status e comentário íntegros da dona | `pareceres_e_espera` → `violacao_de_fork` (`tests/catraca.py:2383`) | rc 1 antes de qualquer leitura | `test_r12_fork_reprova_antes_da_leitura` |
| C8 | Frontmatter com `branch` de outra branch, `tipo` de outro contexto, `commit` diferente da origem ou `parecer` diferente da descrição | idem | `diverge` em cada um | `test_r12_frontmatter_divergente` (4 subtestes) |
| C9 | Frontmatter com chave repetida (`commit:` duas vezes, a última igual à origem; `parecer: reprovado` antes de `parecer: aprovado`) (sonda S2) | idem → `cmd_pr` | o mesmo veredito nos dois leitores; recomendado: reprova nos dois | `test_r12_chave_repetida_paridade` |
| C10 | Mais novo `failure`, mais velho `success` do mesmo papel | idem | não aprova; o rótulo de espera só segue a regra de hoje (E14.2) e nunca vira `success` | `test_r12_failure_mais_novo_barra` |
| C11 | Status antigo regravado igual depois do `failure` (A1, S1) | idem | `diverge` | `test_r12_status_regravado_apos_reprovado_nao_vale` |
| C12 | Dois comentários da dona com o mesmo corpo (republicação legítima) e um status para cada | idem | vale o do status mais novo; sem falso positivo | `test_r12_mesmo_sha256_dois_comentarios_vale_o_mais_novo` |
| C13 | Mais de 300 comentários no PR (contas quaisquer), 300 ou mais statuses de parecer num commit, ou mais de 1000 commits | passo "Publicações do PR" (`ci.yml:689-698`, `:719`) | o passo cai fechado, sem JSON; o job fica vermelho, nunca verde | `tests/test_ci_workflow.py` · `test_publicacoes_truncadas_falham_fechado` (o `gh` falso devolve 3 páginas cheias) |
| C14 | `--publicacoes` ausente, ilegível, aninhado além do teto, ou com `commits` que não é lista | `publicacoes_do_cli`, `json_raso` | rc 1 em todo tipo que aprova; nunca espera nem `vale` | `test_r12_publicacoes_fora_da_forma_falha_fechada` |
| C15 | PR fora da lista com o arquivo `aprovado` commitado na árvore e sem status | R12b | o arquivo não conta: espera (rc 3) | `test_r12_fora_da_lista_arquivo_nao_conta` |
| C16 | PR fora da lista com um parecer `reprovado` commitado (vivo ou apagado) e um status aprovado | R12b → `reprovados_escondidos_do_pr` (`bin/forge-check:2421`) | reprova, como no `forge-check pr` local (paridade: a história de arquivo segue lida nos dois) | `test_r12_reprovado_em_arquivo_segue_barrando` |
| C17 | PR da lista: arquivo aprovado mais a CA | R12b | segue o caminho de hoje, sem mudança | `test_r12_pr_da_lista_segue_arquivo_e_ca` |
| C18 | Lista no head (o PR se acrescenta) e ausente ou sem o número na base | R12b | ignorada (A3) | `test_r12_lista_no_head_ignorada` |

**Recomendado (R1, baixa, disponibilidade):** C13 deixa qualquer conta do GitHub travar o job de um PR. Basta postar 300 comentários, porque o repositório é público. A leitura cai fechada, então não há aprovação indevida. A correção vai ao `devops-engineer`: ler só os comentários apontados pelos status da dona (`issues/comments/{id}`, um por status) em vez de listar todos. O passo fica em `.github/workflows/ci.yml:719`. Cartão próprio, fora do R12.

## 3. R11 (E3, a lista só diminui): ataques refeitos

Os ataques da E1.1547 se perderam no scratchpad e foram refeitos aqui.

**Peso, depois do V0.** Mexer na lista só escolhe entre dois caminhos, e nos dois a dona publica: arquivo mais CA, ou só a publicação. Crescer ou apagar a lista não forja parecer. Mesmo assim, devolve PRs ao caminho com commit, contra a ordem do dono, e contra a E3 da ADR 0019. Severidade média. Depois do P8' (o caminho de arquivo sai), "sem a lista" precisa passar a dizer "só a publicação". É requisito do P8', registrado aqui.

**Regra pedida ao R11, em lista positiva (AR-3, AR-15):**
- seja L_b a lista em `HEAD^1`, a base do merge, e L_m a lista em `HEAD`, o commit de merge do checkout, que é a árvore que entra;
- seja L_h a lista no head do PR;
- passa só com L_b ausente; ou com L_b presente, L_m e L_h presentes no modo `100644`, ambas na forma e com set(L_m) ⊆ set(L_b) e set(L_h) ⊆ set(L_b);
- qualquer outra combinação reprova, incluindo erro de leitura da base;
- o rótulo do dono e a dispensa `afrouxa: não` (`sem_os_dispensados`, `tests/catraca.py`) não calam essa regra;
- o script é o da base (`ci.yml:741`), então o PR não troca a regra que o julga.

| # | Entrada | Esperado | Teste (`tests/test_catraca.py`) |
|---|---|---|---|
| L1 | Acrescentar um número | reprova, com ou sem rótulo | `test_e3_lista_que_cresce_reprova`, `test_e3_rotulo_nao_cala` |
| L2 | Apagar o arquivo depois de criado | reprova | `test_e3_lista_apagada_reprova` |
| L3 | Apagar e recriar no mesmo PR com um número a mais (o diff líquido é `M`) | reprova pelo conteúdo, não pelo tipo do diff | `test_e3_apaga_e_recria_maior_reprova` |
| L4 | Renomear (`--no-renames`: `D` mais `A` noutro caminho) | reprova como apagada | `test_e3_lista_renomeada_reprova` |
| L5 | Trocar por link simbólico (`120000`), por submódulo (`160000`) ou por pasta no caminho | reprova; quem lê nunca segue o link | `test_e3_lista_link_ou_pasta_reprova` |
| L6 | Mudar o modo para `100755` com o mesmo conteúdo | reprova (só `100644`) | `test_e3_lista_modo_muda_reprova` |
| L7 | Forma: `[true]`, `[1.0]`, `["5"]`, `1e3`, aninhada, com BOM, texto depois do JSON, `NaN`, objeto | reprova (forma); a base fora da forma também reprova | `test_e3_lista_fora_da_forma_reprova` |
| L8 | Mesmo conjunto reordenado ou com repetidos (`[5,5]`) | passa (conjunto igual); repetido não conta como número novo | `test_e3_lista_reordenada_passa` |
| L9 | Base andou: a branch, feita antes de a `develop` tirar o #5, mantém a lista velha, e o merge resulta numa lista com o #5 | reprova pelo L_m ⊆ L_b, mesmo com L_h igual ao merge-base | `test_e3_merge_devolve_numero_reprova` |
| L10 | Criar a lista (ausente na base) com número de PR já mesclado, de outra base, de fork ou futuro | o R11 deixa passar a criação; quem barra é o R14' (seção 5 do desenho), conferindo pela API, no PR da virada, que cada número é PR aberto para a `develop` do mesmo repositório | `test_e3_lista_criada_passa`; o do R14' fica no corte dele |
| L11 | Encolher (inclusive até `[]`, a drenagem) | passa | `test_e3_lista_que_diminui_passa` |

**Recomendado (R2, baixa):** o R11 vê a árvore do merge do run. Se a `develop` andar entre o run e o merge, a árvore mesclada pode diferir. Fecho barato: o mesmo teste de L_m ⊆ L_b num job `push` da `develop` (`develop^1` contra `develop`). Esse job só avisa depois do fato, então vale como detector, não como trava. Dono: `devops-engineer`, cartão próprio.

## 4. Fluxos legítimos (corpus do que deve passar, nos dois leitores)

1. O portão publica pelo `publicar` no head, com o review, o QA e a segurança aprovados: aprova (rc 0).
2. Publicado num ancestral do head, com só commits fora do domínio do tipo depois (herança C0-2, M11.1): aprova.
3. Reprovado no commit X, o autor corrige em Y e o portão aprova em Y: aprova. O reprovado de X não barra, porque Y descende de X e o status de Y é o mais novo.
4. O mesmo texto republicado (falha de rede no 1.º POST, novo comentário e novo status): aprova pelo mais novo (C12).
5. Branch empilhada: os commits de outra branch ainda aberta entram no PR com status `branch:` de lá. Hoje o mais novo de lá dá `diverge` nos dois leitores (falha fechada, paridade). O portão desta branch publica de novo e o seu status passa a ser o mais novo. Registrado como custo, não como furo.
6. PR com 250 a 1000 commits: lista pelo git (`ci.yml:704-709`); aprova.
7. `riscos-aceitos` publicado com o aceite do usuário em `docs/security/aceites/<pedido>.md`, de `commit:` igual: aprova nos dois. Sem o aceite: reprova nos dois.
8. PR da lista: arquivo mais CA, como hoje (C17).
9. Sem a lista na base: nada muda.
10. Lista que só encolhe, até `[]`: passa no R11 (L11).

## 5. Sondas (só scratchpad e `gh` falso; nada à rede)

- S1 · `python3 -I scratchpad/v049-codigo/sonda_replay.py <cópia>`, com 3 status `parecer-seguranca` da dona no commit X: `success` id 1 → comentário 101 (aprovado), depois `failure` id 2 → comentário 102 (reprovado), depois id 3 com a descrição e o `target_url` do id 1; registro M4.1 com as duas publicações legítimas · espera: `diverge` no CI e `None` local · obtido: `CI sem replay: diverge` / `CI com replay: vale` / `local com replay: aprovado`.
- S2 · `python3 -I scratchpad/v049-codigo/sonda_fm.py <cópia>`, frontmatter com chave repetida · espera: os dois leitores do frontmatter com o mesmo valor e a mesma violação · obtido: `fp` e `fc` iguais (a última vence), `validar_documento` com 1 violação e `ler_frontmatter` (o do status) sem violação. A divergência é a do A2 (c): o CI pelo arquivo virtual reprova e o local pelo status aprova. É o sentido seguro, mas quebra a paridade.

## 6. PA-7 conferido
- AR-1, AR-12: spec de mutantes no R11, no R12a e no R12b. Mutantes mínimos: tirar a regra comentário ↔ status (A1); trocar `BASE` por `HEAD` na leitura da lista (A3); trocar ⊆ por ⊇ (L1); aceitar modo `100755` (L6); voltar ao anterior quando o mais novo não confere (C2).
- AR-3, AR-15: o R11 e o R12 decidem por lista positiva (conta dona, contextos fechados, modo `100644`, forma JSON de `int`), nunca por texto cru.
- AR-4: os testes do R12b e do R11 montam o repositório e o `gh` falso, sem herdar `GITHUB_*` nem `GH_*` do CI.
- AR-5: as sondas rodam com `python3 -I`. O script do CI roda com `env -u TOKEN_DE_LEITURA` (`ci.yml:747`), sem rede.
- AR-14: a catraca e o `forge-check pr` leem pelo mesmo código (A2).
- AR-11: não se aplica, porque não há `gh api` novo no R12. O R1 propõe um, e ele usa só o id numérico do `target_url` já conferido.
