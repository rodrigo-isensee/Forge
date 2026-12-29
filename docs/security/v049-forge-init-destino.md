---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-forge-init-destino
commit: 9f307710a65747d867d50de5d87aed36a0599924
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049-forge-init-destino (E1.4062, PR 1828)

Primeira rodada, sobre o diff inteiro contra a base `91917c8c`: `bin/forge-init`, o teste, a spec de mutantes e o fragmento do changelog.

## Gatilhos
Gatilhos: configuração (o `forge-init` grava o settings do projeto e o `core.hooksPath`).

## O que foi conferido
- **Conferência do destino** (`bin/forge-init:49-65`): roda antes de qualquer leitura ou gravação no projeto e sai com código 2. Não chama o git, então não depende do dono da pasta nem da configuração dele. O caminho sai na mensagem por `%q`, sem levar caractere de controle ao terminal. Teste: `test_destino_por_link_do_repositorio_e_recusado_com_o_caminho_real`, que também prova que a orientação da recusa funciona.
- **Leitura do settings local** (`bin/forge-init:212-217`): o bloco do sandbox foi movido para depois das recusas, sem mudar de conteúdo; entre a posição antiga e a nova nada usa as variáveis dele. Teste: `test_settings_local_e_conferido_antes_de_lido`.
- **Hooks ativos** (`bin/forge-init:328`): a procura conta também o hook da pessoa que é link, e ele continua ligado. Só consulta o tipo e a permissão, sem abrir o arquivo. Teste: `test_hook_ativo_por_link_continua_ligado`.
- **Legítimos:** projeto comum, subpasta do repositório, atalho da pessoa fora de repositório (para a raiz e para uma subpasta) e settings da pessoa por link seguem instalando.

Afrouxamento real: não. O diff só acrescenta recusa e aviso; nenhuma guarda sai.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. As observações sem bloqueio foram ao Jarvis pelo relatório da etapa.

Suíte: CI do PR 1828 no head revisado, lido por `gh pr checks`: suíte 1 a 10, instalação, mutação da spec do diff, teto de pulados, catraca e bateria (passos, pareceres, verificações longas) verdes; pendente só `bateria (espera parecer)`, que espera os pareceres.
- ci: 9f307710a65747d867d50de5d87aed36a0599924 verde

Ferramentas: leitura estática do diff e sondas em pasta descartável, com HOME falso, na base e no head. `tests.test_forge_init_destino`: 7 de 7 no head; contra o `forge-init` da base, 3 dos 7 falham. Sem varredura de segredo nem de dependência: o diff não traz nenhum dos dois.
