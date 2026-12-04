# ==========================================
# TAB 4: CODES / SLEVOVÉ KÓDY
# ==========================================
with tab4:
    st.header(T["code_header"])
    df_codes = st.session_state.df_codes
    df_trades = st.session_state.df_trades
    df_claimed = st.session_state.df_claimed

    if active_session_user:
        with st.expander(T["create_code"]):
            new_code_str = st.text_input(T["code_input"], value="VOLBA25").strip().upper()
            code_discount = st.slider(T["code_pct"], 1, 100, 15)
            selected_scope = st.radio(T["code_scope"], [T["scope_global"], T["scope_choose_one"], T["scope_specific"]])

            target_ids_val = "GLOBAL"
            if selected_scope == T["scope_choose_one"]: target_ids_val = "CHOOSE_ONE"
            elif selected_scope == T["scope_specific"]: target_ids_val = st.text_input(T["specific_help"]).strip()

            banned_items_input = st.text_input(T["code_banned_expl"])
            usage_limit = st.slider("Usage Limit per Player" if lang == "English" else "Limit použití na hráče", min_value=1, max_value=10, value=1)

            if st.button(T["btn_create_code"], type="primary"):
                if new_code_str:
                    is_duplicate = False
                    if not df_codes.empty and "code" in df_codes.columns:
                        if new_code_str in df_codes['code'].astype(str).str.upper().values:
                            is_duplicate = True

                    if is_duplicate:
                        existing_code = df_codes[df_codes['code'].astype(str).str.upper() == new_code_str].iloc[0]
                        max_allowed_uses = int(existing_code.get('max_uses', 1)) if pd.notna(existing_code.get('max_uses')) else 1

                        already_claimed_count = 0
                        if not df_claimed.empty and "code" in df_claimed.columns:
                            already_claimed_count = len(df_claimed[(df_claimed['username'].astype(str) == str(active_session_user)) & (df_claimed['code'].astype(str).str.upper() == new_code_str)])

                        remaining_slots = max(0, max_allowed_uses - already_claimed_count)
                        if remaining_slots > 0:
                            bulk_claims = [{"username": active_session_user, "code": new_code_str} for _ in range(remaining_slots)]
                            df_claims_new = pd.DataFrame(bulk_claims)
                            st.session_state.df_claimed = pd.concat([df_claimed, df_claims_new], ignore_index=True)
                            save_sheet_data(st.session_state.df_claimed, "claimed_codes")

                        st.error(f"❌ Duplicate generation blocked! Code `{new_code_str}` already exists. All available uses have been consumed for your account and it is now permanently invalid for you.")
                    else:
                        passed_ownership_check = True
                        banned_tokens = [t.strip() for t in banned_items_input.split(",") if t.strip()]
                        for token in banned_tokens:
                            if token.isdigit():
                                matched_listing = df_trades[df_trades['id'].astype(float) == float(token)]
                                if not matched_listing.empty:
                                    listing_owner = str(matched_listing.iloc[0].get('seller', '')).strip().lower()
                                    if listing_owner != active_session_user.lower() and not is_admin_acting_as_admin:
                                        passed_ownership_check = False

                        if not passed_ownership_check:
                            st.error(T["not_owned_err"])
                        else:
                            new_entry = pd.DataFrame([{"code": new_code_str, "creator": active_session_user, "discount": code_discount, "target_ids": target_ids_val, "banned_items": banned_items_input.strip(), "max_uses": usage_limit}])
                            st.session_state.df_codes = pd.concat([df_codes, new_entry], ignore_index=True)
                            save_sheet_data(st.session_state.df_codes, "codes")
                            st.rerun()

        if not df_codes.empty and "code" in df_codes.columns:
            st.subheader("📋 Your Active Promo Codes & Analytics" if lang == "English" else "📋 Vaše Slevové Kódy a Statistiky")

            for c_idx, c_row in df_codes.iterrows():
                current_code_name = str(c_row['code']).upper()
                creator_lower = str(c_row.get('creator', '')).strip().lower()
                viewer_lower = active_session_user.lower()

                # ─── ADMIN FEATURE: ADMIN VISUALIZES AND CONTROLS EVERY CODE GLOBALLY (hidden while impersonating) ───
                if is_admin_acting_as_admin or creator_lower == viewer_lower:
                    code_claims_df = pd.DataFrame()
                    claims_count = 0
                    if not df_claimed.empty and "code" in df_claimed.columns:
                        code_claims_df = df_claimed[df_claimed['code'].astype(str).str.upper() == current_code_name]
                        claims_count = len(code_claims_df)

                    with st.container(border=True, key=f"card_code_{c_idx}"):
                        col_info, col_act = st.columns([4, 2])
                        with col_info:
                            st.markdown(f'<div class="item-name">🎟️ {esc(current_code_name)}<span class="qty">{esc(str(c_row["discount"]))}% off</span></div>', unsafe_allow_html=True)
                            st.caption(f"Created by: {c_row['creator']} | Max Uses Per Player: {c_row.get('max_uses', 1)}")
                            st.markdown(f"📈 **Total Claims recorded:** `{claims_count}`")

                        with col_act:
                            if st.button("❌ Terminate Code", key=f"del_code_{current_code_name}", use_container_width=True):
                                st.session_state.df_codes = df_codes.drop(c_idx)
                                save_sheet_data(st.session_state.df_codes, "codes")
                                st.rerun()

                            if claims_count > 0:
                                if st.button("♻️ Wipe Total Usage", key=f"wipe_all_{current_code_name}", use_container_width=True):
                                    st.session_state.df_claimed = df_claimed[df_claimed['code'].astype(str).str.upper() != current_code_name]
                                    save_sheet_data(st.session_state.df_claimed, "claimed_codes")
                                    st.rerun()

                        # ─── ADMIN FEATURE: ADMIN MANUALLY INJECTS CUSTOM TARGET CLAIMS (hidden while impersonating) ───
                        if is_admin_acting_as_admin:
                            with st.expander("🛠️ Admin: Inject New Code Target Usage Entry"):
                                inject_target_user = st.text_input("Username to record use for:", key=f"inj_usr_{current_code_name}").strip().lower()
                                if st.button("Force Inject Custom Claim Entry", key=f"inj_btn_{current_code_name}"):
                                    if inject_target_user:
                                        new_claim_row = pd.DataFrame([{"username": inject_target_user, "code": current_code_name}])
                                        st.session_state.df_claimed = pd.concat([df_claimed, new_claim_row], ignore_index=True)
                                        save_sheet_data(st.session_state.df_claimed, "claimed_codes")
                                        st.success(f"Injected usage claim entry for {inject_target_user}!")
                                        st.rerun()

                        if claims_count > 0:
                            with st.expander(f"🔍 View Users / Delete Specific Usage ({claims_count})"):
                                for claim_idx, claim_row in code_claims_df.iterrows():
                                    claim_user = claim_row['username']
                                    c_user_col, c_btn_col = st.columns([4, 2])
                                    with c_user_col:
                                        st.text(f"👤 Player: {claim_user}")
                                    with c_btn_col:
                                        if st.button("Delete Entry", key=f"rem_entry_{current_code_name}_{claim_user}_{claim_idx}"):
                                            st.session_state.df_claimed = df_claimed.drop(claim_idx)
                                            save_sheet_data(st.session_state.df_claimed, "claimed_codes")
                                            st.rerun()
