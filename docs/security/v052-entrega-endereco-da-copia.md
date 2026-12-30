---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-endereco-da-copia
commit: 58d00d006c37646e2df731cd3ed1f6df061b66d8
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, endereço da cópia na entrega (E900.1371, PR 2039)

**Veredito:** reprovado. A recusa cobre a config da cópia, direta ou incluída, mas não o ambiente, que o brief pede; e o CI do head está vermelho por três causas do próprio diff. **Afrouxamento real: não:** a entrega só ganhou recusas, e nenhuma guarda ou asserção saiu.

Gatilhos: controle do Forge (conferência da entrega), execução de git com config de terceiros.

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:530 · a conferência descarta as `GIT_CONFIG_*` do ambiente, mas o `ls-remote` da gravação as usa: com `insteadOf` ou `remote.origin.url` vindos do ambiente, a entrega é gravada sem o envio ao repositório do projeto
- A2 (bloqueante) tests/test_selo_e_entrega.py:679 · o teste troca o `origin` antes de gerar o brief e cai no CI (BRIEF-BASE-ATUAL-CONFERIDO); o controle da mutação fica vermelho e a guarda que decide se o head é do Forge fica sem prova
- A3 (bloqueante) tests/test_selo_e_entrega.py:634 · o repositório nu criado por `clone --bare` não recebe `remoto_sem_manutencao`; `tests/test_ambiente_git.py` cai no CI e aqui
- A4 (bloqueante) bin/forge-testes:351 · o teste passou a ler `.claude-plugin/plugin.json`, e o mapa não roda `test_selo_e_entrega` quando esse arquivo muda; `tests/test_testes_tocados.py` cai no CI

## Sondas
- S1 · head do Forge fora do GitHub, `GIT_CONFIG_KEY_0=url.<repositório local>.insteadOf` com o endereço do projeto no valor · espera: rc 1, nada gravado · obtido: rc 0, entrega conferida gravada (sem a variável: rc 1)
- S2 · mesmo head, `remote.origin.url` vazio e depois o repositório local, por `GIT_CONFIG_COUNT=2` · espera: rc 1, nada gravado · obtido: rc 0, entrega conferida gravada

## Detalhe dos achados
**A1.** Severidade baixa · esforço P · dono: tech-lead. Caminho: quem roda a conferência com essas variáveis no ambiente (um agente, ou um script que as exporta) grava como enviado um head que só existe num repositório local. Limite: na etapa de código do Forge, a prova do CI ainda pede o PR no mesmo head (nas sondas ela foi simulada), e o merge segue com os portões dele. Bloqueia por ser requisito escrito do brief e por a conferência ler um conjunto de config diferente do que a busca usa.
Correção mínima: além da leitura atual, resolver o endereço com as `GIT_CONFIG_*` do ambiente que o `git()` repassa (`git ls-remote --get-url origin`, sem rede, com a config do usuário e a do sistema de fora) e exigir o mesmo repositório do projeto. **Não recusar todo `insteadOf` do ambiente:** há sessão legítima que injeta um, de ssh para https do mesmo repositório. Conferido: o comando devolve o endereço trocado em S1 e S2 e o do projeto na sessão legítima. Pedir teste para os três casos, com as formas `GIT_CONFIG_COUNT` e `GIT_CONFIG_PARAMETERS`.

**A2.** Esforço P · dono: tech-lead. Os testes novos que passam no CI selam o brief antes de trocar o `origin`; a mesma ordem aqui é a correção sugerida, não executada.

**A3 e A4.** Esforço P · dono: tech-lead. A3: chamar `remoto_sem_manutencao(outra)` depois do clone. A4: incluir o módulo na regra do mapa.

## Formas conferidas
Recusadas: `insteadOf` e `pushInsteadOf` na config da cópia, por `include`, por `includeIf` (pasta e branch), no escopo da worktree e em caixa alta; `origin` com o endereço errado em primeiro lugar, ou o certo apagado por um valor vazio. Com `remote.origin.vcs` a conferência do endereço passa, mas a gravação é recusada, porque o remoto não responde. Com o endereço certo primeiro e outro depois, passa, e está correto: a leitura usa o primeiro. Seguem passando: a troca na config do usuário e o mesmo repositório por https ou ssh.

## CI e testes
No head revisado, o CI terminou vermelho: as partes 1, 4 e 6 da suíte, a mutação de `tests/mutantes/v0481-d2-no-brief-2.json` e o agregador. As quedas são as de A2, A3 e A4. As duas specs novas de mutação ficaram verdes. Aqui, a classe `Entrega` de `tests/test_selo_e_entrega.py` passou (26 testes), inclusive o teste de A2, que só cai no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas em repositório de brinquedo, sem rede. Versões mais antigas do git não foram exercitadas.
