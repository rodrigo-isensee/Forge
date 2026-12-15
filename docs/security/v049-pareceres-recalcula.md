---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-recalcula
commit: d43cc36bee3680e7f5a586bdd5fa995d443c9b64
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2303, PR 1501: revalidação do delta da volta E1.2290)

## Gatilhos
Gatilhos: workflow de CI com permissão de escrita (`actions: write`), controle do Forge (portão de pareceres).

## Escopo e verificação
- ci: d43cc36bee3680e7f5a586bdd5fa995d443c9b64 verde (run 49465531630, `pull_request`, concluído com sucesso; o head 49312fdb só acrescenta `docs/reviews/`, e o run dele também está verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`).
- Delta lido (`forge-check parecer delta`, intervalo `28d1f8e3..49312fdb`): `.github/workflows/pareceres.yml`, `tests/test_pareceres_recalcula.py`, `tests/test_pareceres_recalcula_jq.py` (novo) e as duas specs de `tests/mutantes/`. A rodada anterior (E1.2270, commit 28d1f8e3) fica no git e não é recopiada.
- Testes do diff rodados na cópia de revisão: 17 testes, OK.

## Leitura do delta
1. **Guarda de fork agora testada.** O filtro do run (`pareceres.yml:61`) e o `FILTRO_JOB` (`pareceres.yml:49`) rodam com o jq real em `tests/test_pareceres_recalcula_jq.py`, extraídos do próprio arquivo: run de fork, `head_repository` nulo, nome parecido (`o/r2`) e lista vazia não dão nada; o job só sai com pareceres vermelho ou o agregador de espera verde. O filtro novo do PR (`pareceres.yml:58`) roda com o jq real em `FiltroDoPrComJq`: PR fechado, de fork, de fork apagado, de outra base, de nome parecido e lista vazia não dão head. Mutações manuais na cópia de rascunho: remover a condição de `head_repository` derruba 3 testes; trocar `$p.id` por `.[0].id` derruba 1; remover a condição de `base.repo` derruba 1. As guardas de estado aberto e de `head.repo` têm mutante na spec `tests/mutantes/v049-pareceres-recalcula-2.json`, morto no CI.
2. **Sha em vários PRs.** O `first` (`pareceres.yml:58`) escolhe um PR só, aberto e com head e base deste repositório; PR de fork nunca dá o head, então um fork não desvia a reexecução. Dois PRs abertos do próprio repositório com o mesmo commit (PR empilhado) fazem o bot reexecutar o job de um deles. O ganho é nulo: o job relê os pareceres e decide pelo script da base (`ci.yml`), e o outro PR fica no rerun à mão. É vivacidade, não segurança, e só quem tem escrita monta o caso.
3. **Corrida do head.** Entre a leitura do PR e a do run, o head pode avançar: o run do head novo em andamento sai com `::warning::` e sem POST (`pareceres.yml:63`); o run já terminado do head novo é reexecutado, e o job confere o head e a cobertura do parecer pelo ADR 0019 (só commits de parecer depois do revisado). A reexecução não muda o veredito, só o relê. Duas execuções do grupo de concorrência por sha (`pareceres.yml:22-24`) em shas diferentes do mesmo PR podem coincidir; a segunda vê o run em andamento e sai sem POST, ou o POST falha e o job fica vermelho, sem efeito no portão.
4. **Injeção em `run:`.** O bloco `run:` (`pareceres.yml:50-68`) não tem nenhuma expressão do contexto; o `sha`, o `context` e o `state` do evento entram por `env:` (`pareceres.yml:41-46`). O head novo vem da API, de um PR do próprio repositório, e vai entre aspas no `-f head_sha` e no `echo`; não há `eval`. O texto do `::warning::` leva o sha do head e o id e o estado do run, valores da plataforma sem quebra de linha, então não injeta comando de workflow. O id do job segue só com dígitos (`pareceres.yml:67`).
5. **`actions: write` com o evento `status`.** O `permissions:` do job segue só `actions: write` (`pareceres.yml:37-38`), sem checkout, ação de terceiros nem segredo; a chamada nova (`commits/<sha>/pulls`) é leitura de dado público num repositório público. O evento `status` só roda o arquivo da branch padrão, e quem grava status precisa de escrita no repositório base; forjar o status só custa uma releitura. A guarda do `if:` (`pareceres.yml:34`) ficou documentada como redundante no evento `status` (`pareceres.yml:32-33`), e a defesa de fork passou para os filtros do PR e do run, ambos testados.

## Achados anteriores
- A1 (recomendado, guarda de fork sem teste): corrigido. O filtro do run roda com o jq real sobre run de fork, e remover a condição derruba 3 testes.
- A2 (recomendado, `FILTRO_JOB` sem teste): corrigido. O filtro roda sobre listas de jobs nos quatro casos pedidos e em mais quatro, e trocar o id do job escolhido derruba 1 teste.

## Riscos aceitos e ferramentas
Nenhum risco aceito, nenhum achado novo. Faltam no PATH desta estação as ferramentas de varredura de workflow, de lint de workflow e de segredos (lacuna registrada). A leitura do delta foi manual, e as mutações usaram o jq local. O delta não traz segredo nem dependência nova.
