---
tipo: review
contrato: 1
pedido: v049
branch: dependabot/github_actions/develop/actions/setup-node-7.2.0
commit: a4e6735c7e506bd5ca8ce2a529a8e655967cd742
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049, PR 1286 (Dependabot, actions/setup-node 4.4.0 para 7.2.0) (E1.812)

Diff revisado: `0577bd10..a4e6735c`, 2 arquivos, 3 linhas trocadas por 3. Classe C pelo protegido da catraca (`forge-check pr --previo`).

- ci: a4e6735c7e506bd5ca8ce2a529a8e655967cd742 verde (check runs do SHA: suíte em 10 partes, instalação python 3.14, bateria python 3.14, passos, verificações longas, teto de pulados, árvore já provada; fora só `catraca`, que espera o rótulo do dono)

## Achados
- A1 (recomendado) .github/workflows/ci.yml:412 · procede o A1 do devops: o corpo do PR do robô não traz `## Sem teste` (T1) e não se edita (skill ci-cd); a justificativa vai num comentário do PR no merge, com o texto da seção Parecer, até o forge-check aceitar o comentário no lugar do corpo.

## Sondas

## Parecer
Aprovado no head a4e6735c.

- Escopo (item 1): só a troca do pino de `actions/setup-node` em `ci.yml:412` (job instalação python 3.14), `ci.yml:535` (job da suíte) e `diario.yml:77`, de `49933ea5...` (v4.4.0) para `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0`. Busca por `actions/setup-node` em `.github/`: só essas 3 ocorrências, todas trocadas. `with:`, `if:` e a ordem dos passos intactos.
- Pino (item 2, ci-cd): SHA de 40 caracteres com a tag em comentário; `gh api repos/actions/setup-node/git/ref/tags/v7.2.0` devolve `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`, tipo `commit` (conferido de novo nesta revisão).
- Salto de major (4 para 7): a leitura das quebras de v5, v6 e v7 está nos pareceres aprovados de devops (`51f08b8b`, `docs/devops/v049-dependabot-setup-node-7.md`) e de segurança (`6e28f357`, `docs/security/v049-dependabot-setup-node-7.md`); cito, sem refazer. A única entrada usada é `node-version: "24"` literal, e o repositório não versiona arquivo de pacote, então o cache automático novo não atua.
- Testes (item 7): não há lógica nova; o teste do pino é o próprio CI do PR, que executa o passo trocado nos jobs instalação e suíte, verdes no SHA revisado. O `diario.yml` não roda em PR, mas usa o mesmo passo e a mesma entrada.
- Commits (item 9): um commit do robô, mensagem padrão do Dependabot; não se reescreve.

Texto da seção para o A1 (comentário no PR 1286, sem editar o corpo do robô):

```
## Sem teste
- .github/workflows/ci.yml, .github/workflows/diario.yml: só troca o pino por SHA de actions/setup-node (v4.4.0 para v7.2.0, SHA 8fccf151 conferido com a tag) e o comentário de versão, sem lógica nova. O teste é o CI deste PR, que executa o passo trocado nos jobs "instalação (python 3.14)" e "suíte (python 3.12)", verdes no a4e6735c; o diario.yml usa o mesmo passo com a mesma entrada (versão fixa 24).
```

Fora do commit revisado, impede o merge e não muda este veredito: no head da branch (`51f08b8b`), o job `teto de pulados (python 3.12)` falha em `NeutralidadeDoNucleo.test_nucleo_sem_termos_de_stack` por dois termos de stack no `docs/devops/v049-dependabot-setup-node-7.md` (fora das pastas ignoradas, ao contrário de `docs/reviews/`). Conserto do autor daquele parecer (devops-engineer): reescrever os dois termos ou registrar a exceção em `tests/config.json`.

Rótulo `afrouxa-regra` pela catraca: do dono, não pedido nem aplicado aqui.
