---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-instala-versao
commit: a834783c0edda4ef01d451d1c8785ab0127eeed0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049, PR 1587 (PR-2 do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO), revalidação E1.2923

Gatilhos: codigo-executado-fora-do-sandbox (bin/forge_sempre_atual.py), dependencia-externa (CLI `claude plugin`, tags do remoto), segredos-e-configuracao (`extraKnownMarketplaces`).

**afrouxamento real: não.** O delta acrescenta contenção à falha de sha e fecha a guarda que abria sem sha conferido; o oráculo `tests/test_oraculo_sempre_atual.py` está intocado desde 414fe084 e as 59 asserções passam.

## Delta lido
`forge-check parecer delta` desde o parecer anterior (414fe084, reprovado), não só desde 552d890e: as voltas E1.2782 e E1.2912 mexeram em produção e nenhum parecer de segurança as cobriu. No domínio, só `bin/forge_sempre_atual.py`: `recusar_sha`, `barrar_recusados`, `fechar_barrados`, `voltar_recusados`, a chave `barrados` no estado e a comparação de sha em `:708`. Fora do domínio: testes, specs de mutante e o fragmento do changelog. De 552d890e a a834783c só há testes e specs (âncoras `de` alinhadas à fonte e dois testes novos que matam os mutantes da guarda `:621`), sem produção.

## Achados anteriores
- A1 (bloqueante): fechado. `recusar_sha` (`:604`) grava o commit em `barrados` e põe o escopo em `falhou:sha`; `voltar_recusados` (`:635`) volta à última boa ou, sem ela, grava aviso persistente. Na abertura seguinte, `barrar_recusados` (`:614`) e `fechar_barrados` (`:627`) mantêm o mesmo commit fora de `em_dia` e de `registrar_boa` (o `checar` pula o escopo com resultado em `self.res`). A linha do terminal diz a versão que está no disco. Provas: `test_sha_recusado_sem_ultima_boa_fica_barrado_na_2a_abertura`, `test_sha_recusado_com_ultima_boa_volta_a_ela`, `test_sha_recusado_com_ultima_boa_segue_na_boa_na_2a_abertura`, `test_sha_recusado_sem_boa_diz_a_versao_que_esta_no_disco`. As sondas S1 e S2 do parecer anterior estão cobertas por esses testes.
- A2 (recomendado): fechado. `:708` compara sem `self.sha_da_tag and`; sem sha conferido, recusa (`test_sha_conferido_vazio_falha_fechado`).
- Cartão fora do delta (sem mudança): `voltar` (`:807`) reinstala a última boa sem comparar o sha instalado com o conferido, e agora também serve a `voltar_recusados`. Explorar exige mover também a tag antiga no remoto; segue como cartão.

Conferi os desvios do barrado: fixação do dono, instalada mais nova, falha de `update` e de `origem_conferida` deixam o escopo com resultado em `self.res` e a marca em `barrados`, sem virar boa. Só versão ou sha outros soltam a marca, e soltar não promove o commit recusado. O estado em `~/` só é gravável por quem já é o dono: sem caminho de ataque novo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head a834783c verde em todos os checks concluídos (suíte 10/10, instalação, mutação das sete specs do diff, teto de pulados); só `bateria (espera parecer)` aguarda este parecer. Rodei localmente `tests.test_sempre_atual` (177, ok) e o oráculo (59, ok). Sem varredura de segredos nem SAST: o delta não traz credencial nem dependência nova.
