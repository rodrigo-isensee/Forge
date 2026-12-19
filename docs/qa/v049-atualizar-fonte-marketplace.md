---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-fonte-marketplace
commit: 3a16f6a57ac200889c86f3ddc5c5556948498b82
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049 atualizar-fonte-marketplace (E1.2915, PR 1588, revalidação no head 3a16f6a5)

- ci: 3a16f6a57ac200889c86f3ddc5c5556948498b82 verde via c7870dd11832e152b05f8f9ec73a11ac439562c3

Comentário: o run de CI do 3a16f6a5 não existe concluído (o envio do parecer seguinte o substituiu); o do descendente c7870dd1 (run 50480990358) fechou verde, e o diff 3a16f6a5..c7870dd1 é só `docs/reviews/` e `docs/security/` (G3.7). `gh pr checks 1588`: tudo pass (suíte 10/10, instalação, teto de pulados, mutação das 4 specs do PR, catraca e conferência); só `bateria (espera parecer)` pendente, que espera este parecer. Afrouxamento real: não (nenhum teste removido nem enfraquecido; as specs só ganharam mutantes M26 a M39 e três `de` foram atualizados ao texto novo da linha, com o `para` na mesma troca; o forge-init passa a recusar mais, não menos).

Escopo: `forge-check parecer delta` lista o intervalo desde o head do QA anterior (5cc1a74f), que inclui o que o brief chama de delta desde e680e4ec (o parecer de QA anterior está gravado em 5cc1a74f; divergência registrada, vale o que a ferramenta lista). Conferi o diff de `bin/forge-init`, `bin/forge-atualizar`, `bin/forge-testes`, das specs de mutante e do teste contra os `CA` do pedido (V4.1 a V4.7): nenhuma mudança de escopo; as guardas novas são as respostas aos achados de review (A1 a A3) e de segurança (S1 a S5).

## Critério → teste → resultado
Critérios do pedido (V4, sem especificação de UX nem contrato de API). Os da primeira rodada seguem passando na suíte do CI do head; abaixo, o que o delta mudou ou somou.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do QA anterior: gravação do settings com O_NOFOLLOW (V4.3) | `ForgeInitRecusaLink.test_o_nofollow_barra_a_troca_por_link_depois_da_checagem`; mutante M27 (e M35 no `import os`) | arquivo vira link depois da checagem; ELOOP (`Errno 40`), alvo intacto | passou; M27 morre (conferido à mão) |
| A5 de segurança: link pendente em `CLAUDE.md` e `.githooks/pre-push` é mantido sem `--forcar`, não gravado (V4.3) | `ForgeInitRecusaLink.test_link_pendente_em_arquivo_do_modelo_nao_cria_nada_fora_do_projeto` (dois subtestes); mutante M39 | alvo do link pendente não é criado; link segue link; saída `mantido` | passou; M39 morre (conferido à mão) |
| Link em pasta do caminho ou em settings/local recusado antes do laço; `--forcar` recusa link em qualquer item (V4.3) | testes da classe `ForgeInitRecusaLink`; M26, M28 a M31 | pasta link, settings de projeto, settings local, `--forcar` | passou |
| `autoUpdate` irmão de `source`, leitura limitada do settings do projeto, entrada sem `source` ou não objeto (V4.2) | `test_auto_update_irmao_de_source_decide_a_igualdade`, `test_nota_do_projeto_le_o_auto_update_no_nivel_da_entrada`, `test_settings_do_projeto_link_ou_grande_nao_e_lido`, `test_entrada_sem_source_ou_que_nao_e_objeto_nao_decide`; M32 a M38 | link para /dev/zero, arquivo acima de 1 MiB, lista no lugar de objeto | passou |
| Mensagem do comando único só vale depois de trocar a fonte (review A3) | `test_mensagem_traz_o_comando_unico_com_a_fonte_fixada_e_nao_escreve_o_settings`; M34 | texto "depois de trocar a fonte" | passou |

## Provas à mão
- Cobertura de mutante: `bin/forge-mutante --cobertura --base e680e4ec9` (rev c7870dd1): todas as condições de guarda mudadas em `bin/forge-atualizar` (:174, :181, :195, :205) e `bin/forge-init` (:100, :173, :181, :182, :185, :204) saem `coberta`; `:117` (A1) agora tem o M27. Nenhuma linha de guarda sem mutante.
- Mutantes M27 e M39 (os dois que o QA anterior e a segurança pediram), à mão numa cópia em `$TMPDIR` do head (`git archive`), `python3 -m unittest` do teste próprio: sem mutação, 2 testes OK; M27 (`os.O_TRUNC | os.O_NOFOLLOW` para `os.O_TRUNC`): FAILED (failures=1); M39 (`-e || -L` para só `-e`): `AssertionError: True is not false : o init criou o alvo do link pendente fora do projeto`, FAILED (failures=2, os dois subtestes). Cópia só minha, árvore do autor intocada.
- Rodada completa de `bin/forge-mutante` local: sem veredito aqui (`forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`). O veredito completo vem do CI do descendente: jobs `mutação (specs do diff)` das specs `v049-atualizar-fonte-marketplace.json`, `-2`, `-3` e `-4` todos pass no run 50480990358.
- Vermelho antes do verde: `bin/forge-testes --vermelho` não rodou pelo mesmo semáforo; a prova por teste novo é o mutante: M27, M35 e M39 derrubam exatamente os testes novos (A1 e A5) com o código sem a guarda, que é a base equivalente destes dois testes. Os demais testes novos do delta (M26 a M38) têm o mutante verde no CI (spec -3 pass, 58s).
- Janela de carga: sem E2E de navegador nem medição de velocidade; a carga não condiciona o veredito. Leitura do cgroup indisponível a esta rodada (host acima do teto do semáforo).
- Sem E2E, acessibilidade nem contrato de API: ferramenta de linha de comando; nada pulado.
